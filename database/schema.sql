CREATE TABLE IF NOT EXISTS sessions (
 id INTEGER PRIMARY KEY, session_uuid TEXT NOT NULL UNIQUE,
 source_type TEXT NOT NULL, source_name TEXT NOT NULL, camera_name TEXT,
 start_time TEXT NOT NULL, end_time TEXT, processing_status TEXT NOT NULL,
 selected_device TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS vehicles (
 id INTEGER PRIMARY KEY, session_id INTEGER NOT NULL REFERENCES sessions(id),
 tracking_id INTEGER NOT NULL, vehicle_type TEXT NOT NULL, first_seen TEXT NOT NULL,
 last_seen TEXT NOT NULL, confidence REAL NOT NULL, UNIQUE(session_id, tracking_id)
);
CREATE TABLE IF NOT EXISTS riders (
 id INTEGER PRIMARY KEY, session_id INTEGER NOT NULL REFERENCES sessions(id),
 tracking_id INTEGER NOT NULL, vehicle_tracking_id INTEGER NOT NULL,
 first_seen TEXT NOT NULL, last_seen TEXT NOT NULL, helmet_status TEXT NOT NULL,
 helmet_confidence REAL NOT NULL, UNIQUE(session_id, tracking_id)
);
CREATE TABLE IF NOT EXISTS violations (
 id INTEGER PRIMARY KEY, session_id INTEGER NOT NULL REFERENCES sessions(id),
 vehicle_tracking_id INTEGER NOT NULL, rider_tracking_id INTEGER NOT NULL,
 violation_timestamp TEXT NOT NULL, confidence REAL NOT NULL, evidence_path TEXT,
 event_status TEXT NOT NULL DEFAULT 'Pending review', UNIQUE(session_id, rider_tracking_id)
);
CREATE TABLE IF NOT EXISTS detection_events (
 id INTEGER PRIMARY KEY, session_id INTEGER NOT NULL REFERENCES sessions(id),
 frame_number INTEGER NOT NULL, event_type TEXT NOT NULL, tracking_id INTEGER NOT NULL,
 confidence REAL NOT NULL, created_at TEXT NOT NULL, UNIQUE(session_id, event_type, tracking_id)
);
CREATE INDEX IF NOT EXISTS violation_timestamp_idx ON violations(violation_timestamp);
CREATE INDEX IF NOT EXISTS detection_timestamp_idx ON detection_events(created_at);
