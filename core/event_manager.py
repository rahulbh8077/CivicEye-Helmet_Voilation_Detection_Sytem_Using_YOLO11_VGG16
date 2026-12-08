from datetime import datetime, timezone
from uuid import uuid4

from config.settings import ROOT

EVIDENCE = ROOT / "data/evidence"


def save_evidence(original, annotated, session, rider):
    import cv2
    import numpy as np

    folder = EVIDENCE / datetime.now(timezone.utc).strftime("%Y/%m/%d")
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / f"violation_{session}_{rider}_{uuid4().hex}.jpg"
    success, encoded = cv2.imencode(".jpg", np.vstack([original, annotated]))
    if not success:
        raise OSError("Could not encode evidence.")
    temporary = path.with_suffix(".tmp")
    try:
        temporary.write_bytes(encoded.tobytes())
        temporary.replace(path)
    finally:
        temporary.unlink(missing_ok=True)
    return str(path.relative_to(ROOT))


def prune_evidence(database, days):
    from datetime import timedelta

    cutoff = (datetime.now(timezone.utc) - timedelta(days=days)).isoformat()
    with database.connection() as connection:
        rows = connection.execute(
            "SELECT id, evidence_path FROM violations WHERE violation_timestamp < ? AND evidence_path IS NOT NULL",
            (cutoff,)).fetchall()
        for row in rows:
            path = (ROOT / row["evidence_path"]).resolve()
            if path.is_relative_to(EVIDENCE.resolve()):
                path.unlink(missing_ok=True)
                connection.execute("UPDATE violations SET evidence_path=NULL WHERE id=?", (row["id"],))
