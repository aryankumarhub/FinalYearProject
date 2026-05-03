from flask import request
from datetime import datetime


def require_json_fields(required_fields: list):
    """
    Validates that request JSON is present and contains all required_fields.
    Returns (data, None) on success or (None, error_message) on failure.
    """
    data = request.get_json(silent=True)
    if not data:
        return None, "Request body must be valid JSON"
    missing = [f for f in required_fields if f not in data or data[f] in (None, "")]
    if missing:
        return None, f"Missing required fields: {', '.join(missing)}"
    return data, None


def parse_iso_timestamp(ts_string: str):
    """
    Parses an ISO-8601 timestamp string into a datetime object.
    Returns (datetime, None) or (None, error_message).
    """
    try:
        return datetime.fromisoformat(ts_string), None
    except (ValueError, TypeError):
        return None, f"Invalid timestamp format: '{ts_string}'. Expected ISO-8601 (e.g. 2026-03-19T10:30:00)"


def validate_rfid_uid(uid: str):
    """
    Sanity check: RFID UIDs must be 1-50 alphanumeric characters (upper-cased).
    Accepts hex UIDs (Mifare Classic) and plain alphanumeric IDs used in testing.
    Returns (uid_upper, None) or (None, error_message).
    """
    if not uid or not isinstance(uid, str):
        return None, "rfid_uid must be a non-empty string"
    uid = uid.strip().upper()
    if not uid.isalnum():
        return None, f"rfid_uid '{uid}' must contain only alphanumeric characters"
    if len(uid) > 50:
        return None, "rfid_uid must be at most 50 characters"
    return uid, None


def validate_positive_int(value, field_name: str):
    """
    Ensures a value is a positive integer.
    Returns (int_value, None) or (None, error_message).
    """
    try:
        v = int(value)
        if v <= 0:
            raise ValueError
        return v, None
    except (ValueError, TypeError):
        return None, f"'{field_name}' must be a positive integer"
