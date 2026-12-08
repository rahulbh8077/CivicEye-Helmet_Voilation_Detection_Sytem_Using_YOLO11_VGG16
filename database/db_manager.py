from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path
import sqlite3
from uuid import uuid4


def now():
    return datetime.now(timezone.utc).isoformat(timespec="milliseconds")


class Database:
    def __init__(self, path):
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with self.connection() as db:
            db.execute("PRAGMA journal_mode=WAL")
            db.executescript(Path(__file__).with_name("schema.sql").read_text(encoding="utf-8"))

    @contextmanager
    def connection(self):
        db = sqlite3.connect(self.path, timeout=10)
        db.row_factory = sqlite3.Row
        try:
            db.execute("PRAGMA foreign_keys=ON")
            with db:
                yield db
        finally:
            db.close()

    def start(self, source_type, source_name, camera_name, device):
        with self.connection() as db:
            cursor = db.execute("""INSERT INTO sessions
                (session_uuid, source_type, source_name, camera_name, start_time, processing_status, selected_device)
                VALUES (?, ?, ?, ?, ?, 'Running', ?)""",
                (uuid4().hex, source_type, source_name, camera_name, now(), device))
            return cursor.lastrowid

    def finish(self, session, status, device):
        with self.connection() as db:
            db.execute("UPDATE sessions SET end_time=?, processing_status=?, selected_device=? WHERE id=?",
                       (now(), status, device, session))

    def record(self, session, frame, counts, riders, violations, observed=()):
        timestamp = now()
        vehicles = {vehicle.tracking_id: vehicle for vehicle in observed}
        vehicles.update((vehicle.tracking_id, vehicle) for vehicle, _ in counts)
        with self.connection() as db:
            db.executemany("""INSERT INTO vehicles
                (session_id, tracking_id, vehicle_type, first_seen, last_seen, confidence)
                VALUES (?, ?, ?, ?, ?, ?) ON CONFLICT(session_id, tracking_id) DO UPDATE SET
                last_seen=excluded.last_seen, confidence=MAX(vehicles.confidence, excluded.confidence)""",
                ((session, vehicle.tracking_id, vehicle.class_name, timestamp, timestamp, vehicle.confidence)
                 for vehicle in vehicles.values()))
            for vehicle, event in counts:
                db.execute("""INSERT OR IGNORE INTO detection_events
                    (session_id, frame_number, event_type, tracking_id, confidence, created_at)
                    VALUES (?, ?, ?, ?, ?, ?)""",
                    (session, frame, event, vehicle.tracking_id, vehicle.confidence, timestamp))
            db.executemany("""INSERT INTO riders
                (session_id, tracking_id, vehicle_tracking_id, first_seen, last_seen, helmet_status, helmet_confidence)
                VALUES (?, ?, ?, ?, ?, ?, ?) ON CONFLICT(session_id, tracking_id) DO UPDATE SET
                vehicle_tracking_id=excluded.vehicle_tracking_id, last_seen=excluded.last_seen,
                helmet_status=CASE WHEN excluded.helmet_status='UNKNOWN' THEN riders.helmet_status ELSE excluded.helmet_status END,
                helmet_confidence=CASE WHEN excluded.helmet_status='UNKNOWN' THEN riders.helmet_confidence ELSE excluded.helmet_confidence END""",
                ((session, rider, bike, timestamp, timestamp, status, confidence)
                 for rider, bike, status, confidence in riders))
            db.executemany("""INSERT OR IGNORE INTO violations
                (session_id, vehicle_tracking_id, rider_tracking_id, violation_timestamp, confidence, evidence_path)
                VALUES (?, ?, ?, ?, ?, ?)""",
                ((session, bike, rider, timestamp, confidence, path)
                 for bike, rider, confidence, path in violations))

    def rows(self, query, values=()):
        with self.connection() as db:
            return [dict(row) for row in db.execute(query, values)]

    def summaries(self):
        return self.rows("""SELECT s.*,
          (SELECT COUNT(*) FROM detection_events e WHERE e.session_id=s.id) AS total_vehicles,
          (SELECT COUNT(*) FROM detection_events e JOIN vehicles v ON v.session_id=e.session_id
             AND v.tracking_id=e.tracking_id WHERE e.session_id=s.id AND v.vehicle_type='motorcycle') AS motorcycles,
          (SELECT COUNT(*) FROM riders r WHERE r.session_id=s.id) AS riders,
          (SELECT COUNT(*) FROM riders r WHERE r.session_id=s.id AND helmet_status='HELMET') AS helmet,
          (SELECT COUNT(*) FROM riders r WHERE r.session_id=s.id AND helmet_status='NO_HELMET') AS no_helmet,
          (SELECT COUNT(*) FROM riders r WHERE r.session_id=s.id AND helmet_status='UNKNOWN') AS unknown,
          (SELECT COUNT(*) FROM violations v WHERE v.session_id=s.id) AS violations
          FROM sessions s ORDER BY s.id DESC""")
