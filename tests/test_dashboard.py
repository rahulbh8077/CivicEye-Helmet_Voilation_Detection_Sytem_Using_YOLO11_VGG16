from streamlit.testing.v1 import AppTest

from config.settings import ROOT, Settings
from database.db_manager import Database
from models.vehicle_detector import Detection


def test_dashboard_starts_and_pages_render(tmp_path):
    app = AppTest.from_file(ROOT / "app.py", default_timeout=40)
    app.session_state["settings"] = Settings(database_path=str(tmp_path / "traffic.sqlite"),
                                              helmet_model=str(tmp_path / "missing.pt"))
    app.run()
    assert not app.exception
    assert not app.error
    assert "Helmet detection model not configured" in app.warning[0].value
    assert app.metric[-1].value == "N/A"
    for page in ("Live Surveillance", "Video Analysis", "Image Analysis", "Vehicle Analytics",
                 "Helmet Violations", "Evidence Records", "Reports & Exports",
                 "Model Configuration", "System Settings"):
        app.sidebar.radio[0].set_value(page).run()
        assert not app.exception, page
        assert not app.error, page


def test_dashboard_renders_populated_session_records(tmp_path):
    path = str(tmp_path / "observed.sqlite")
    db = Database(path)
    session = db.start("RTSP", "Test camera", "Test camera", "cpu")
    bike = Detection("motorcycle", 3, .9, 0, 0, 30, 60, 8, 4)
    db.record(session, 8, [(bike, "positive")], [(9, 4, "NO_HELMET", .9)], [(4, 9, .9, None)])
    db.finish(session, "Completed", "cpu")
    app = AppTest.from_file(ROOT / "app.py", default_timeout=40)
    app.session_state["settings"] = Settings(database_path=path)
    app.run()
    assert app.metric[0].value == "1"
    assert app.metric[3].value == "0.0%"
    for page in ("Vehicle Analytics", "Helmet Violations", "Reports & Exports"):
        app.sidebar.radio[0].set_value(page).run()
        assert not app.exception, page
        assert not app.error, page
        assert app.dataframe, page
