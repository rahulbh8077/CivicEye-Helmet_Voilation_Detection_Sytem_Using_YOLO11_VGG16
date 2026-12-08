from io import BytesIO

import pytest
from openpyxl import load_workbook

from database.db_manager import Database
from models.vehicle_detector import Detection
from utils.export_utils import export_report


@pytest.fixture
def rows(tmp_path):
    db = Database(tmp_path / "db" / "test.sqlite")
    session = db.start("Video", "traffic.mp4", None, "cpu")
    car = Detection("car", 2, .9, 0, 0, 1, 1, 10, 7)
    for frame in (10, 11):
        db.record(session, frame, [(car, "seen")], [(9, 7, "NO_HELMET", .8)],
                  [(7, 9, .8, None)])
    db.finish(session, "Completed", "cpu")
    return db.summaries()


def test_deduplication(rows):
    row = rows[0]
    assert row["riders"] == row["total_vehicles"] == row["no_helmet"] == row["violations"] == 1
    assert row["helmet"] == row["motorcycles"] == 0
    assert row["processing_status"] == "Completed"


def test_reports(rows):
    assert "traffic.mp4" in export_report(rows, "CSV").decode("utf-8-sig")
    workbook = load_workbook(BytesIO(export_report(rows, "Excel")))
    assert workbook.active.max_row == 2
    assert export_report(rows, "PDF").startswith(b"%PDF")
