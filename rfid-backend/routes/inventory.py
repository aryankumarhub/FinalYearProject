"""
Module 2 — QR Inventory Declaration
POST /api/v1/inventory/declare

Flow:
  1. Validate qr_token  →  boxes table  →  get box
  2. Validate rfid_uid  →  users table  →  get user
  3. Stock check BEFORE deduction
  4. Find most recent ACCESS_GRANTED log for (user_id, box_id)  →  access_logs
  5. Insert into inventory_transactions linked to that session_id
  6. Deduct current_stock in boxes
  7. Return remaining stock
"""

from flask import Blueprint
from datetime import datetime
from models.db import SessionLocal
from models.models import User, Box, AccessLog, InventoryTransaction
from utils.validators import require_json_fields, validate_rfid_uid, validate_positive_int
from utils.response import success, error, server_error

inventory_bp = Blueprint("inventory", __name__)


@inventory_bp.route("/inventory/declare", methods=["POST"])
def declare_inventory():
    db = SessionLocal()
    try:
        # ── Input validation ──────────────────────────────────────────────────
        data, err = require_json_fields(["qr_token", "rfid_uid", "quantity_taken", "purpose"])
        if err:
            return error(err, 400)

        uid, err = validate_rfid_uid(data["rfid_uid"])
        if err:
            return error(err, 400)

        qty, err = validate_positive_int(data["quantity_taken"], "quantity_taken")
        if err:
            return error(err, 400)

        qr_token = str(data["qr_token"]).strip()
        purpose  = str(data["purpose"]).strip()
        job_id   = str(data.get("job_id", "")).strip() or None

        # ── Step 1: Validate qr_token → get box ───────────────────────────────
        box = db.query(Box).filter(Box.box_id == qr_token).first()
        if not box:
            return error("Invalid or unrecognised QR token", 404)

        # ── Step 2: Validate rfid_uid → get user ──────────────────────────────
        user = db.query(User).filter(User.rfid_uid == uid).first()
        if not user:
            return error("RFID card not registered", 404)
        if not user.is_active:
            return error("User account is inactive", 403)

        # ── Step 3: Stock check BEFORE deduction ─────────────────────────────
        if box.current_stock < qty:
            return error("Insufficient stock in box", 409)

        # ── Step 4: Find most recent ACCESS_GRANTED log for (user, box) ───────
        log = (
            db.query(AccessLog)
            .filter(
                AccessLog.user_id  == user.id,
                AccessLog.box_id   == box.id,
                AccessLog.decision == "GRANTED",
            )
            .order_by(AccessLog.timestamp.desc())
            .first()
        )
        if not log:
            return error("No recent granted access log found for this user and box", 403)

        # ── Step 5: Insert into inventory_transactions ─────────────────────────
        transaction = InventoryTransaction(
            session_id=log.session_id,
            user_id=user.id,
            box_id=box.id,
            quantity_taken=qty,
            purpose=purpose,
            submitted_at=datetime.utcnow(),
        )
        db.add(transaction)

        # ── Step 6: Deduct current_stock ─────────────────────────────────────
        box.current_stock -= qty
        db.commit()
        db.refresh(transaction)

        return success(
            {
                "status": "declared",
                "transaction_id": transaction.id,
                "box": box.box_id,
                "qty_taken": qty,
                "remaining_stock": box.current_stock,
                "job_id": job_id,
            }
        )

    except Exception as e:
        db.rollback()
        return server_error(str(e))
    finally:
        db.close()
