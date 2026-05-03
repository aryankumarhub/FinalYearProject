# RFID-Based Smart Inventory Access Control — Backend API

Flask REST API skeleton for the RFID Access Control & Asset Tracking system.

## Quick Start

```bash
# 1. Clone / navigate to the project
cd rfid-backend

# 2. Create virtual environment
python3 -m venv .venv
source .venv/bin/activate      # Windows: .venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Configure environment
cp .env.example .env
# Edit .env with your PostgreSQL credentials

# 5. Run
python app.py
```

API will be available at `http://localhost:5000/api/v1/`

---

## Endpoints

| Module | Method | Route | Description |
|--------|--------|-------|-------------|
| 1 | POST | `/api/v1/access/request` | RFID access evaluation |
| 2 | POST | `/api/v1/inventory/declare` | QR inventory declaration |
| 3 | GET  | `/api/v1/admin/logs` | Paginated access logs |
| 4 | POST | `/api/v1/admin/users/register` | Register RFID card/user |
| 5 | POST | `/api/v1/admin/permissions` | Set box permission |
| 6 | GET  | `/api/v1/health` | Health check (ESP32 ping) |
| 7 | POST | `/api/v1/events/log` | Exception event logger |

---

## Project Structure

```
rfid-backend/
├── app.py                  ← Flask app init + blueprint registration
├── .env                    ← DB credentials (git-ignored)
├── .env.example            ← Template for .env
├── requirements.txt
├── routes/
│   ├── access.py           ← Module 1: RFID access request
│   ├── inventory.py        ← Module 2: QR inventory declaration
│   ├── admin.py            ← Modules 3–5: admin operations
│   ├── health.py           ← Module 6: health check
│   └── events.py           ← Module 7: exception event logger
├── models/
│   └── db.py               ← psycopg2 connection helper + ping_db()
└── utils/
    ├── validators.py       ← Shared input validation helpers
    └── response.py         ← success() / error() / server_error() helpers
```

---

## Completing the Skeleton

Search for `# TODO:` comments throughout the codebase — each one marks a stub
that needs a real database query. The comments include the exact SQL to use.

Key areas:
- `routes/access.py` — user lookup, permission check, daily count, log insert
- `routes/inventory.py` — box/user lookup, stock update, transaction insert
- `routes/admin.py` — all three admin routes need real queries
- `routes/events.py` — event insert and foreign-key lookups

---

## Sample Requests

**Access request (granted)**
```bash
curl -X POST http://localhost:5000/api/v1/access/request \
  -H "Content-Type: application/json" \
  -d '{"rfid_uid":"A1B2C3D4","box_id":"A2","timestamp":"2026-03-19T10:30:00"}'
```

**Health check**
```bash
curl http://localhost:5000/api/v1/health
```

**Register user**
```bash
curl -X POST http://localhost:5000/api/v1/admin/users/register \
  -H "Content-Type: application/json" \
  -d '{"rfid_uid":"A1B2C3D4","full_name":"Raj Patel","role":"worker","email":"raj@factory.com"}'
```
