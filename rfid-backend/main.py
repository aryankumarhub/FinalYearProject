"""
FastAPI entry point — serves static frontend files and mounts API routes.
Run: uvicorn main:app --reload --port 8000
"""

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse, RedirectResponse
from fastapi.middleware.cors import CORSMiddleware
import os

app = FastAPI(title="RFID Access Control", version="1.0.0")

# Allow the Flask dev server (5001) and browser to call this API
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── Static files ──────────────────────────────────────────────────────────────
# Serves /static/dashboard.html, /static/qr-form.html, etc.
_static_dir = os.path.join(os.path.dirname(__file__), "static")
app.mount("/static", StaticFiles(directory=_static_dir), name="static")


# ── Convenience routes ────────────────────────────────────────────────────────
@app.get("/", include_in_schema=False)
def root():
    return FileResponse(os.path.join(_static_dir, "dashboard.html"))


@app.get("/dashboard", include_in_schema=False)
def dashboard():
    return FileResponse(os.path.join(_static_dir, "dashboard.html"))


@app.get("/qr", include_in_schema=False)
def qr_form():
    """QR scan landing page — expects ?box_id=A1&session_id=xxx query params."""
    return FileResponse(os.path.join(_static_dir, "qr-form.html"))


# ── API routes go here ────────────────────────────────────────────────────────
# Import and include your router modules, e.g.:
#
#   from routes.access     import router as access_router
#   from routes.inventory  import router as inv_router
#   from routes.admin      import router as admin_router
#
#   app.include_router(access_router)
#   app.include_router(inv_router)
#   app.include_router(admin_router)
#
# Expected endpoints (consumed by the dashboard and QR form):
#   POST /access-request          {rfid_uid, box_id}
#   POST /inventory-log           {session_id, quantity, purpose}
#   GET  /admin/dashboard         → {today_attempts, today_granted, today_denied, boxes, last_access}
#   GET  /admin/logs              → {logs, pagination}
#   GET  /admin/inventory         → {transactions, pagination}
#   GET  /admin/users             → {users}
#   POST /admin/users             {rfid_uid, full_name, role, email}
#   PUT  /admin/users/{id}/revoke
#   POST /admin/permissions       {user_id, box_id, allowed_days, time_from, time_to, daily_limit, granted_by}
#   GET  /qr/{box_id}             → QR code image


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
