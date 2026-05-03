"""
Module 6 — Health Check + ESP32 Ping
GET /api/v1/health

Called by the ESP32 on boot to verify cloud/API connectivity.
Also useful for load-balancer liveness probes.
"""

from flask import Blueprint
from datetime import datetime, timezone
from models.db import ping_db
from utils.response import success

health_bp = Blueprint("health", __name__)


@health_bp.route("/health", methods=["GET"])
def health_check():
    db_ok = ping_db()
    return success(
        {
            "status": "ok" if db_ok else "degraded",
            "db": "connected" if db_ok else "unreachable",
            "timestamp": datetime.now(timezone.utc).isoformat(),
        },
        status=200,  # always 200 so ESP32 can parse; check "status" field in firmware
    )
