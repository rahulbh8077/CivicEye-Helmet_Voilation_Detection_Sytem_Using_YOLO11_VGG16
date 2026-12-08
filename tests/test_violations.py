from config.settings import Settings
from core import event_manager
from core.rider_association import Association
from core.violation_engine import ViolationEngine
from models.helmet_detector import HelmetStatus
from models.vehicle_detector import Detection


def rider(track, x):
    bike = Detection("motorcycle", 3, .9, 0, 50, 100, 100, 1, 5)
    person = Detection("person", 0, .9, x, 0, x + 20, 75, 1, track)
    return Association(person, bike, .9, True), (x, 0, x + 20, 20)


def test_multiple_riders_confirm_independently():
    engine = ViolationEngine(Settings())
    matches = [rider(1, 20), rider(2, 50)]
    for tick in range(1, 6):
        decisions = [engine.update(match, HelmetStatus.NO_HELMET, .9, box, tick, tick / 10)
                     for match, box in matches]
        assert [confirmed for _, confirmed in decisions] == [tick == 3] * 2


def test_unknown_and_low_confidence_never_confirm():
    engine = ViolationEngine(Settings())
    match, box = rider(1, 20)
    for tick in range(1, 6):
        status, confirmed = engine.update(match, HelmetStatus.NO_HELMET, .2, box, tick, tick / 10)
        assert status == HelmetStatus.UNKNOWN
        assert not confirmed


def test_evidence_jpeg(monkeypatch, tmp_path):
    import numpy as np
    from PIL import Image

    monkeypatch.setattr(event_manager, "ROOT", tmp_path)
    monkeypatch.setattr(event_manager, "EVIDENCE", tmp_path / "data/evidence")
    frame = np.zeros((30, 20, 3), dtype=np.uint8)
    path = tmp_path / event_manager.save_evidence(frame, frame, 1, 2)
    with Image.open(path) as evidence:
        assert evidence.size == (20, 60)


def test_pipeline_records_each_confirmed_rider_with_evidence(monkeypatch, tmp_path):
    import numpy as np
    from types import SimpleNamespace

    from core import detection_pipeline as module
    from database.db_manager import Database

    monkeypatch.setattr(event_manager, "ROOT", tmp_path)
    monkeypatch.setattr(event_manager, "EVIDENCE", tmp_path / "data/evidence")
    database = Database(tmp_path / "traffic.sqlite")
    session = database.start("Video", "traffic.mp4", None, "cpu")
    model = SimpleNamespace(predict=lambda *args, **kwargs: object())
    pipeline = module.Pipeline(Settings(), "cpu", model, helmet=object())
    pipeline.database, pipeline.session = database, session
    pipeline.tracker = SimpleNamespace(update=lambda result, image: result)
    matches = [rider(1, 20)[0], rider(2, 50)[0]]
    objects = [matches[0].vehicle, *(match.rider for match in matches)]
    monkeypatch.setattr(module, "detections", lambda result, frame: objects)
    monkeypatch.setattr(pipeline, "_classify", lambda image, person:
                        (HelmetStatus.NO_HELMET, .9, (person.x1, 2, person.x2, 22)))
    source = np.zeros((200, 200, 3), dtype=np.uint8)
    image = np.zeros((100, 100, 3), dtype=np.uint8)
    for frame in range(1, 6):
        result = pipeline.process(image, frame, frame / 25, original=source)
    events = database.rows("SELECT rider_tracking_id, evidence_path FROM violations ORDER BY rider_tracking_id")
    assert [event["rider_tracking_id"] for event in events] == [1, 2]
    assert result.violations == 2
    assert all((tmp_path / event["evidence_path"]).is_file() for event in events)
