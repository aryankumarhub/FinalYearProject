"""
Module 7 — Exception Event Logger
POST /api/v1/events/log

Records anomalous events detected by the ESP32 firmware or server-side logic
(e.g. rapid retry, forced open, tamper alert) into exception_events table.
"""

from flask import Blueprint
from datetime import datetime
from models.db import SessionLocal
from models.models import User, Box, ExceptionEvent
from utils.validators import require_json_fields, validate_rfid_uid
from utils.response import success, error, server_error

events_bp = Blueprint("events", __name__)

VALID_EVENT_TYPES = {
    "rapid_retry",
    "forced_open",
    "tamper_alert",
    "unknown_card",
    "timeout",
    "hardware_fault",
}


@events_bp.route("/events/log", methods=["POST"])
def log_event():
    """
    Body: { "rfid_uid", "box_id", "event_type", "description" }
    rfid_uid may be null/empty for events where the card is unknown.
    """
    db = SessionLocal()
    try:
        data, err = require_json_fields(["box_id", "event_type", "description"])
        if err:
            return error(err, 400)

        # rfid_uid is optional
        raw_uid = data.get("rfid_uid", "").strip()
        if raw_uid:
            uid, err = validate_rfid_uid(raw_uid)
            if err:
                return error(err, 400)
        else:
            uid = None

        box_label   = str(data["box_id"]).strip().upper()
        event_type  = str(data["event_type"]).strip().lower()
        description = str(data["description"]).strip()

        if event_type not in VALID_EVENT_TYPES:
            return error(
                f"Unknown event_type '{event_type}'. Valid types: {', '.join(sorted(VALID_EVENT_TYPES))}",
                400,
            )

        # Look up user_id from rfid_uid if present
        user    = db.query(User).filter(User.rfid_uid == uid).first() if uid else None
        user_id = user.id if user else None

        # Look up box numeric id from label
        box = db.query(Box).filter(Box.box_id == box_label).first()
        if not box:
            return error(f"Box '{box_label}' not found", 404)

        # Insert event
        event = ExceptionEvent(
            user_id=user_id,
            box_id=box.id,
            event_type=event_type,
            description=description,
            timestamp=datetime.utcnow(),
        )
        db.add(event)
        db.commit()
        db.refresh(event)

        return success(
            {
                "status":     "logged",
                "event_id":   event.id,
                "event_type": event_type,
                "box":        box_label,
                "rfid_uid":   uid,
                "created_at": event.timestamp.isoformat(),
            },
            status=201,
        )

    except Exception as e:
        db.rollback()
        return server_error(str(e))
    finally:
        db.close()
