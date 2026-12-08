from types import SimpleNamespace

import numpy as np
import pytest

from config.settings import Settings
from models.helmet_detector import HelmetStatus, classify
from models.person_detector import split_detections
from models.vehicle_detector import Detection, Detector, detections


def test_mock_checkpoint(tmp_path, monkeypatch):
    import ultralytics

    weight = tmp_path / "mock.pt"
    weight.touch()
    monkeypatch.setattr(ultralytics, "YOLO", lambda filename, task:
                        SimpleNamespace(task=task, names={0: "helmet", 1: "no_helmet"}))
    assert Detector(str(weight), {"helmet", "no_helmet"}).model.task == "detect"
    with pytest.raises(ValueError, match="labels"):
        Detector(str(weight), {"head"})


def box(cls, track):
    return SimpleNamespace(cls=np.array([cls]), conf=np.array([.9]),
                           xyxy=np.array([[1., 2., 30., 40.]]), id=np.array([track]))


def test_structured_detections():
    result = SimpleNamespace(names={0: "person", 3: "motorcycle"}, boxes=[box(0, 7), box(3, 9)])
    vehicles, people = split_detections(detections(result, 12))
    assert vehicles == [Detection("motorcycle", 3, .9, 1., 2., 30., 40., 12, 9)]
    assert people[0].class_name == "person"
    assert people[0].tracking_id == 7


@pytest.mark.parametrize("label,confidence,expected", [
    ("helmet", .8, HelmetStatus.HELMET),
    ("no_helmet", .8, HelmetStatus.NO_HELMET),
    ("no_helmet", .5, HelmetStatus.UNKNOWN),
    ("person", .99, HelmetStatus.UNKNOWN),
])
def test_helmet_status(label, confidence, expected):
    item = Detection(label, 0, confidence, 1, 2, 3, 4, 0)
    assert classify([item], Settings())[0] == expected


def test_missing_helmet_detection():
    assert classify([], Settings()) == (HelmetStatus.UNKNOWN, 0.)
