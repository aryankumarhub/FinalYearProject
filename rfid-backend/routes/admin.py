"""
Admin routes — Modules 3, 4, 5

Module 3 — GET  /api/v1/admin/logs           — paginated access log list
Module 4 — POST /api/v1/admin/users/register — register a new RFID card / user
Module 5 — POST /api/v1/admin/permissions    — assign box permission to a user
"""

from flask import Blueprint, request
from datetime import datetime
from sqlalchemy import func, or_
from models.db import SessionLocal
from models.models import User, Box, BoxPermission, AccessLog
from utils.validators import require_json_fields, validate_rfid_uid, validate_positive_int
from utils.response import success, error, server_error

admin_bp = Blueprint("admin", __name__)


# ── Module 3 — Get Access Logs ────────────────────────────────────────────────

from sqlalchemy import func

# ── Module 3 — Get Access Logs ────────────────────────────────────────────────

@admin_bp.route("/admin/logs", methods=["GET"])
def get_access_logs():
    db = SessionLocal()
    try:
        page = max(1, int(request.args.get("page", 1)))
        per_page = min(100, max(1, int(request.args.get("per_page", 20))))
        offset = (page - 1) * per_page

        logs = (
            db.query(AccessLog)
            .order_by(AccessLog.timestamp.desc())
            .offset(offset)
            .limit(per_page)
            .all()
        )

        total = db.query(AccessLog).count()

        formatted_logs = []
        for log in logs:
            formatted_logs.append({
                "timestamp": log.timestamp.isoformat() if log.timestamp else None,
                "user": log.user.name if log.user else "Unknown",
                "box": log.box.box_id if log.box else "Unknown",
                "decision": log.decision,
                "reason": log.reason,
            })

        return {
            "logs": formatted_logs,
            "pagination": {
                "page": page,
                "per_page": per_page,
                "total": total,
                "pages": -(-total // per_page),
            },
        }

    except Exception as e:
        return {"error": str(e)}, 500

    finally:
        db.close()
# ── Module 4 — Register RFID Card / User ──────────────────────────────────────

@admin_bp.route("/admin/users/register", methods=["POST"])
def register_user():
    """
    Registers a new RFID card and user in the users table.
    Body: { "rfid_uid", "full_name", "role", "email" }
    """
    db = SessionLocal()
    try:
        data, err = require_json_fields(["rfid_uid", "full_name", "role", "email"])
        if err:
            return error(err, 400)

        uid, err = validate_rfid_uid(data["rfid_uid"])
        if err:
            return error(err, 400)

        full_name = str(data["full_name"]).strip()
        role      = str(data["role"]).strip().lower()
        email     = str(data["email"]).strip().lower()

        VALID_ROLES = {"worker", "supervisor", "admin"}
        if role not in VALID_ROLES:
            return error(f"Invalid role '{role}'. Must be one of: {', '.join(VALID_ROLES)}", 400)

        # Duplicate check
        existing = db.query(User).filter(
            or_(User.rfid_uid == uid, User.email == email)
        ).first()
        if existing:
            return error("A user with this RFID UID or email already exists", 409)

        # Insert
        new_user = User(
            rfid_uid=uid,
            name=full_name,
            role=role,
            email=email,
            is_active=True,
            created_at=datetime.utcnow(),
        )
        db.add(new_user)
        db.commit()
        db.refresh(new_user)

        return success(
            {
                "status":    "registered",
                "user_id":   new_user.id,
                "rfid_uid":  new_user.rfid_uid,
                "full_name": new_user.name,
                "role":      new_user.role,
                "email":     new_user.email,
            },
            status=201,
        )

    except Exception as e:
        db.rollback()
        return server_error(str(e))
    finally:
        db.close()


# ── Module 5 — Set Box Permission ─────────────────────────────────────────────

@admin_bp.route("/admin/permissions", methods=["POST"])
def set_permission():
    """
    Grants a user access to a box with time/day/limit constraints.
    Body: { "user_id", "box_id", "allowed_days", "time_from", "time_to",
            "daily_limit", "granted_by" }
    box_id is the numeric DB id of the box.
    """
    db = SessionLocal()
    try:
        data, err = require_json_fields(
            ["user_id", "box_id", "allowed_days", "time_from", "time_to", "daily_limit", "granted_by"]
        )
        if err:
            return error(err, 400)

        user_id,     err = validate_positive_int(data["user_id"],     "user_id")
        if err: return error(err, 400)
        box_id_int,  err = validate_positive_int(data["box_id"],      "box_id")
        if err: return error(err, 400)
        granted_by,  err = validate_positive_int(data["granted_by"],  "granted_by")
        if err: return error(err, 400)
        daily_limit, err = validate_positive_int(data["daily_limit"], "daily_limit")
        if err: return error(err, 400)

        allowed_days = str(data["allowed_days"]).strip()
        time_from    = str(data["time_from"]).strip()
        time_to      = str(data["time_to"]).strip()

        # FK validation
        user = db.query(User).filter(User.id == user_id).first()
        if not user:
            return error("User not found", 404)
        box = db.query(Box).filter(Box.id == box_id_int).first()
        if not box:
            return error("Box not found", 404)

        # Upsert: update if permission already exists for (user_id, box_id)
        existing = db.query(BoxPermission).filter(
            BoxPermission.user_id == user_id,
            BoxPermission.box_id  == box.id,
        ).first()

        if existing:
            existing.allowed_days = allowed_days
            existing.time_from    = time_from
            existing.time_to      = time_to
            existing.daily_limit  = daily_limit
            existing.granted_by   = granted_by
            existing.is_active    = True
            db.commit()
            perm_id = existing.id
        else:
            perm = BoxPermission(
                user_id=user_id,
                box_id=box.id,
                allowed_days=allowed_days,
                time_from=time_from,
                time_to=time_to,
                daily_limit=daily_limit,
                granted_by=granted_by,
                is_active=True,
            )
            db.add(perm)
            db.commit()
            db.refresh(perm)
            perm_id = perm.id

        return success(
            {
                "status":        "permission_set",
                "permission_id": perm_id,
                "user_id":       user_id,
                "box_id":        box_id_int,
                "allowed_days":  allowed_days,
                "time_from":     time_from,
                "time_to":       time_to,
                "daily_limit":   daily_limit,
                "granted_by":    granted_by,
            },
            status=201,
        )

    except Exception as e:
        db.rollback()
        return server_error(str(e))
    finally:
        db.close()
#new
@admin_bp.route("/admin/dashboard", methods=["GET"])
def get_dashboard():
    db = SessionLocal()
    try:
        from sqlalchemy import func, cast, Date
        from datetime import date

        today = date.today()

        total   = db.query(AccessLog).filter(func.date(AccessLog.timestamp) == today).count()
        granted = db.query(AccessLog).filter(func.date(AccessLog.timestamp) == today, AccessLog.decision == "GRANTED").count()
        denied  = db.query(AccessLog).filter(func.date(AccessLog.timestamp) == today, AccessLog.decision == "DENIED").count()

        last = db.query(AccessLog).order_by(AccessLog.timestamp.desc()).first()

        boxes = db.query(Box).all()
        box_data = [{"box_id": b.box_id, "current_stock": b.current_stock} for b in boxes]

        return success({
            "today_attempts": total,
            "today_granted":  granted,
            "today_denied":   denied,
            "boxes":          box_data,
            "last_access":    last.timestamp.isoformat() if last and last.timestamp else None,
        })

    except Exception as e:
        return server_error(str(e))
    finally:
        db.close()
@admin_bp.route("/admin/users", methods=["GET"])
def get_users():
    db = SessionLocal()
    try:
        users = db.query(User).all()
        return success({
            "users": [
                {
                    "id": u.id,
                    "name": u.name,
                    "rfid_uid": u.rfid_uid,
                    "role": u.role,
                    "email": u.email,
                    "is_active": u.is_active,
                }
                for u in users
            ]
        })
    except Exception as e:
        return server_error(str(e))
    finally:
        db.close()


@admin_bp.route("/admin/inventory", methods=["GET"])
def get_inventory():
    db = SessionLocal()
    try:
        from models.models import InventoryTransaction
        transactions = db.query(InventoryTransaction).order_by(InventoryTransaction.submitted_at.desc()).all()
        return success({
            "transactions": [
                {
                    "id": t.id,
                    "session_id": t.session_id,
                    "user_id": t.user_id,
                    "box_id": t.box_id,
                    "quantity_taken": t.quantity_taken,
                    "purpose": t.purpose,
                    "submitted_at": t.submitted_at.isoformat() if t.submitted_at else None,
                }
                for t in transactions
            ]
        })
    except Exception as e:
        return server_error(str(e))
    finally:
        db.close()