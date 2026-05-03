"""
Module 1 — RFID Access Request (Core Module)
POST /api/v1/access/request

Flow:
  1. Look up user by rfid_uid  →  users table
  2. Look up box by label      →  boxes table
  3. Look up permission for (user_id, box_id)  →  permissions table
  4. Evaluate: active status, permission exists, time window, daily limit
  5. Insert decision into access_logs
  6. Return ACCESS_GRANTED or ACCESS_DENIED with reason
"""

import uuid
from flask import Blueprint
from datetime import datetime
from sqlalchemy import func
from models.db import SessionLocal
from models.models import User, Box, BoxPermission, AccessLog
from utils.validators import require_json_fields, parse_iso_timestamp, validate_rfid_uid
from utils.response import success, error, server_error

access_bp = Blueprint("access", __name__)


@access_bp.route("/access/request", methods=["POST"])
def request_access():
    db = SessionLocal()
    try:
        # ── Input validation ──────────────────────────────────────────────────
        data, err = require_json_fields(["rfid_uid", "box_id", "timestamp"])
        if err:
            return error(err, 400)

        uid, err = validate_rfid_uid(data["rfid_uid"])
        if err:
            return error(err, 400)

        box_label = str(data["box_id"]).strip().upper()

        request_time, err = parse_iso_timestamp(data["timestamp"])
        if err:
            return error(err, 400)

        # ── Step 1: Look up user by rfid_uid ──────────────────────────────────
        user = db.query(User).filter(User.rfid_uid == uid).first()

        if not user:
            return _deny_and_log(db, uid, None, box_label, request_time, "Unknown RFID card")

        if not user.is_active:
            return _deny_and_log(db, uid, user.id, box_label, request_time, "User account is inactive")

        # ── Look up box by label ───────────────────────────────────────────────
        box = db.query(Box).filter(Box.box_id == box_label).first()

        if not box:
            return _deny_and_log(db, uid, user.id, box_label, request_time, "Unknown box")

        # ── Step 2: Look up permission for (user_id, box_id) ──────────────────
        perm = db.query(BoxPermission).filter(
            BoxPermission.user_id == user.id,
            BoxPermission.box_id == box.id,
        ).first()

        if not perm:
            return _deny_and_log(db, uid, user.id, box_label, request_time, "No permission for this box")

        # ── Step 3a: Check allowed days ───────────────────────────────────────
        day_abbr = request_time.strftime("%a")
        allowed_days = [d.strip() for d in perm.allowed_days.split(",")]
        if day_abbr not in allowed_days:
            return _deny_and_log(db, uid, user.id, box_label, request_time, f"Access not allowed on {day_abbr}")

        # ── Step 3b: Check time window ────────────────────────────────────────
        request_tod = request_time.time()
        time_from = datetime.strptime(perm.time_from, "%H:%M").time()
        time_to   = datetime.strptime(perm.time_to,   "%H:%M").time()
        if not (time_from <= request_tod <= time_to):
            return _deny_and_log(db, uid, user.id, box_label, request_time, "Outside allowed time window")

        # ── Step 3c: Check daily limit ────────────────────────────────────────
        today_count = db.query(AccessLog).filter(
            AccessLog.user_id  == user.id,
            AccessLog.box_id   == box.id,
            AccessLog.decision == "GRANTED",
            func.date(AccessLog.timestamp) == request_time.date(),
        ).count()

        if today_count >= perm.daily_limit:
            return _deny_and_log(db, uid, user.id, box_label, request_time, "Daily access limit exceeded")

        # ── Step 4: Insert ACCESS_GRANTED log ─────────────────────────────────
        log = AccessLog(
            rfid_uid=uid,
            box_id=box.id,
            user_id=user.id,
            decision="GRANTED",
            reason="Authorized",
            session_id=str(uuid.uuid4()),
            timestamp=request_time,
        )
        db.add(log)
        db.commit()
        db.refresh(log)

        return success(
            {
                "decision": "ACCESS_GRANTED",
                "user": user.name,
                "box": box_label,
                "log_id": log.id,
                "session_id": log.session_id,
            }
        )

    except Exception as e:
        db.rollback()
        return server_error(str(e))
    finally:
        db.close()


# ── Shared helper ─────────────────────────────────────────────────────────────

def _deny_and_log(db, rfid_uid, user_id, box_label, request_time, reason):
    """
    Inserts an ACCESS_DENIED log and returns the denial response.
    user_id may be None if the RFID card is unrecognised.
    """
    try:
        box = db.query(Box).filter(Box.box_id == box_label).first()
        log = AccessLog(
            rfid_uid=rfid_uid,
            box_id=box.id if box else None,
            user_id=user_id,
            decision="DENIED",
            reason=reason,
            session_id=str(uuid.uuid4()),
            timestamp=request_time,
        )
        db.add(log)
        db.commit()
    except Exception:
        db.rollback()

    return success(
        {
            "decision": "ACCESS_DENIED",
            "reason": reason,
            "box": box_label,
            "log_id": None,
        },
        status=200,  # hardware expects 200 regardless of grant/deny
    )
