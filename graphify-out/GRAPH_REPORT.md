# Graph Report - .  (2026-04-30)

## Corpus Check
- Corpus is ~3,301 words - fits in a single context window. You may not need a graph.

## Summary
- 88 nodes · 127 edges · 13 communities detected
- Extraction: 93% EXTRACTED · 7% INFERRED · 0% AMBIGUOUS · INFERRED: 9 edges (avg confidence: 0.82)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- [[_COMMUNITY_Admin User & Permission Management|Admin User & Permission Management]]
- [[_COMMUNITY_Database Connection Layer|Database Connection Layer]]
- [[_COMMUNITY_Access Control & Audit Logging|Access Control & Audit Logging]]
- [[_COMMUNITY_Flask App & Blueprint Registration|Flask App & Blueprint Registration]]
- [[_COMMUNITY_Input Validation Utilities|Input Validation Utilities]]
- [[_COMMUNITY_Exception Event Logger|Exception Event Logger]]
- [[_COMMUNITY_Access Request Core Flow|Access Request Core Flow]]
- [[_COMMUNITY_Admin Route Docs & TODOs|Admin Route Docs & TODOs]]
- [[_COMMUNITY_Inventory Declaration Flow|Inventory Declaration Flow]]
- [[_COMMUNITY_Routes Package Init|Routes Package Init]]
- [[_COMMUNITY_Utils Package Init|Utils Package Init]]
- [[_COMMUNITY_Models Package Init|Models Package Init]]
- [[_COMMUNITY_Flask App Instance|Flask App Instance]]

## God Nodes (most connected - your core abstractions)
1. `request_access()` - 13 edges
2. `declare_inventory()` - 13 edges
3. `log_event()` - 11 edges
4. `success()` - 10 edges
5. `server_error()` - 9 edges
6. `create_app()` - 8 edges
7. `require_json_fields()` - 8 edges
8. `error()` - 8 edges
9. `register_user()` - 8 edges
10. `set_permission()` - 8 edges

## Surprising Connections (you probably didn't know these)
- `RFID-Based Smart Inventory Access Control System` --references--> `create_app()`  [EXTRACTED]
  rfid-backend/README.md → rfid-backend/app.py
- `API v1 URL Prefix Design` --rationale_for--> `create_app()`  [EXTRACTED]
  rfid-backend/README.md → rfid-backend/app.py
- `health_check()` --semantically_similar_to--> `log_event()`  [INFERRED] [semantically similar]
  rfid-backend/routes/health.py → rfid-backend/routes/events.py
- `TODO Stub Pattern (skeleton-to-real-query migration)` --references--> `log_event()`  [EXTRACTED]
  rfid-backend/README.md → rfid-backend/routes/events.py
- `TODO Stub Pattern (skeleton-to-real-query migration)` --references--> `request_access()`  [EXTRACTED]
  rfid-backend/README.md → rfid-backend/routes/access.py

## Hyperedges (group relationships)
- **RFID Access Control Request Flow** — access_request_access, db_users_table, db_permissions_table, db_access_logs_table [EXTRACTED 0.95]
- **QR Inventory Declaration Flow** — inventory_declare_inventory, db_boxes_table, db_users_table, db_access_logs_table, db_inventory_transactions_table [EXTRACTED 0.95]
- **Shared Validation + Response Helper Pattern** — validators_require_json_fields, validators_validate_rfid_uid, response_success, response_error, response_server_error [INFERRED 0.85]

## Communities

### Community 0 - "Admin User & Permission Management"
Cohesion: 0.27
Nodes (10): Registers a new RFID card and user in the users table.     Body: { "rfid_uid", ", Grants a user access to a box with time/day/limit constraints.     Body: { "user, register_user(), set_permission(), error(), Wraps an error message as a JSON error response., Shorthand for HTTP 500 responses., Wraps a dict as a JSON success response. (+2 more)

### Community 1 - "Database Connection Layer"
Cohesion: 0.24
Nodes (8): get_connection(), get_cursor(), ping_db(), Context manager that yields a DictCursor and optionally commits.      Usage:, Returns True if a test query succeeds, False otherwise.     Used by the /health, Returns a raw psycopg2 connection using environment variables.     Caller is res, health_check(), Module 6 — Health Check + ESP32 Ping GET /api/v1/health  Called by the ESP32 on

### Community 2 - "Access Control & Audit Logging"
Cohesion: 0.4
Nodes (10): request_access(), get_access_logs(), Returns a paginated list of access_logs joined with user name and box label., access_logs table (DB schema concept), boxes table (DB schema concept), inventory_transactions table (DB schema concept), permissions table (DB schema concept), users table (DB schema concept) (+2 more)

### Community 3 - "Flask App & Blueprint Registration"
Cohesion: 0.22
Nodes (8): access_bp (Access Blueprint), admin_bp (Admin Blueprint), create_app(), events_bp (Events Blueprint), health_bp (Health Blueprint), inventory_bp (Inventory Blueprint), API v1 URL Prefix Design, RFID-Based Smart Inventory Access Control System

### Community 4 - "Input Validation Utilities"
Cohesion: 0.25
Nodes (8): parse_iso_timestamp(), Parses an ISO-8601 timestamp string into a datetime object.     Returns (datetim, Basic sanity check: RFID UIDs are 8 hex characters (4-byte Mifare Classic)., Ensures a value is a positive integer.     Returns (int_value, None) or (None, e, Validates that request JSON is present and contains all required_fields.     Ret, require_json_fields(), validate_positive_int(), validate_rfid_uid()

### Community 5 - "Exception Event Logger"
Cohesion: 0.22
Nodes (8): exception_events table (DB schema concept), log_event(), Module 7 — Exception Event Logger POST /api/v1/events/log  Records anomalous eve, Body: { "rfid_uid", "box_id", "event_type", "description" }     rfid_uid may be, # TODO: look up user_id from rfid_uid if uid is present, # TODO: look up box numeric id from label, # TODO: replace mock with real DB insert, VALID_EVENT_TYPES (exception event type enum)

### Community 6 - "Access Request Core Flow"
Cohesion: 0.22
Nodes (8): _deny_and_log(), Module 1 — RFID Access Request (Core Module) POST /api/v1/access/request  Flow:, # TODO: replace mock insert with real DB insert, Inserts an ACCESS_DENIED log and returns the denial response.     user_id may be, # TODO: insert real denial log into access_logs, # TODO: replace mock with real DB query, # TODO: replace mock with real DB query, # TODO: replace mock with real DB query

### Community 7 - "Admin Route Docs & TODOs"
Cohesion: 0.22
Nodes (8): Admin routes — Modules 3, 4, 5  Module 3 — GET  /api/v1/admin/logs           — p, # TODO: check for duplicate rfid_uid / email before insert, # TODO: replace mock with real DB insert, # TODO: validate that user_id, box_id, and granted_by actually exist in DB, # TODO: upsert logic — if permission for (user_id, box_id) already exists, updat, # TODO: replace mock with real DB insert, # TODO: build and execute real dynamic query with filters, # TODO: mock response

### Community 8 - "Inventory Declaration Flow"
Cohesion: 0.25
Nodes (7): Module 2 — QR Inventory Declaration POST /api/v1/inventory/declare  Flow:   1. V, # TODO: in real implementation, run stock check BEFORE the deduction, # TODO: replace mock with real DB query, # TODO: replace mock with real DB query, # TODO: replace mock with real DB query, # TODO: replace mock with real DB insert, # TODO: replace mock with real DB update

### Community 9 - "Routes Package Init"
Cohesion: 1.0
Nodes (0): 

### Community 10 - "Utils Package Init"
Cohesion: 1.0
Nodes (0): 

### Community 11 - "Models Package Init"
Cohesion: 1.0
Nodes (0): 

### Community 12 - "Flask App Instance"
Cohesion: 1.0
Nodes (1): Flask Application Instance

## Knowledge Gaps
- **51 isolated node(s):** `Validates that request JSON is present and contains all required_fields.     Ret`, `Parses an ISO-8601 timestamp string into a datetime object.     Returns (datetim`, `Basic sanity check: RFID UIDs are 8 hex characters (4-byte Mifare Classic).`, `Ensures a value is a positive integer.     Returns (int_value, None) or (None, e`, `Wraps a dict as a JSON success response.` (+46 more)
  These have ≤1 connection - possible missing edges or undocumented components.
- **Thin community `Routes Package Init`** (1 nodes): `__init__.py`
  Too small to be a meaningful cluster - may be noise or needs more connections extracted.
- **Thin community `Utils Package Init`** (1 nodes): `__init__.py`
  Too small to be a meaningful cluster - may be noise or needs more connections extracted.
- **Thin community `Models Package Init`** (1 nodes): `__init__.py`
  Too small to be a meaningful cluster - may be noise or needs more connections extracted.
- **Thin community `Flask App Instance`** (1 nodes): `Flask Application Instance`
  Too small to be a meaningful cluster - may be noise or needs more connections extracted.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `success()` connect `Admin User & Permission Management` to `Database Connection Layer`, `Access Control & Audit Logging`, `Exception Event Logger`, `Access Request Core Flow`?**
  _High betweenness centrality (0.203) - this node is a cross-community bridge._
- **Why does `declare_inventory()` connect `Access Control & Audit Logging` to `Inventory Declaration Flow`, `Admin User & Permission Management`, `Input Validation Utilities`?**
  _High betweenness centrality (0.191) - this node is a cross-community bridge._
- **Why does `log_event()` connect `Exception Event Logger` to `Admin User & Permission Management`, `Database Connection Layer`, `Access Control & Audit Logging`, `Input Validation Utilities`?**
  _High betweenness centrality (0.177) - this node is a cross-community bridge._
- **What connects `Validates that request JSON is present and contains all required_fields.     Ret`, `Parses an ISO-8601 timestamp string into a datetime object.     Returns (datetim`, `Basic sanity check: RFID UIDs are 8 hex characters (4-byte Mifare Classic).` to the rest of the system?**
  _51 weakly-connected nodes found - possible documentation gaps or missing edges._