import os
from pathlib import Path

import pytest

from config.settings import Settings
from core.detection_pipeline import Pipeline
from models.vehicle_detector import Detector


def require(env):
    value = os.getenv(env)
    if not value or not Path(value).is_file():
        pytest.skip(f"Set {env} to a local integration fixture.")
    return str(Path(value).resolve())


def test_pretrained_yolo_on_video():
    import cv2

    weights = require("TRAFFIC_TEST_VEHICLE_WEIGHTS")
    video = require("TRAFFIC_TEST_VIDEO")
    detector = Detector(weights)
    settings = Settings(vehicle_model=weights)
    pipeline = Pipeline(settings, "cpu", detector, session=1)
    capture = cv2.VideoCapture(video)
    try:
        for frame in range(1, 4):
            ok, image = capture.read()
            assert ok
            result = pipeline.process(image, frame, frame / 25)
            assert result.image.shape == image.shape
    finally:
        capture.release()


def test_video_worker_records_session_and_exports(monkeypatch, tmp_path):
    import core.video_processor as processor
    from core.video_processor import VideoJob
    from database.db_manager import Database

    weights = require("TRAFFIC_TEST_VEHICLE_WEIGHTS")
    video = require("TRAFFIC_TEST_VIDEO")
    monkeypatch.setattr(processor, "ROOT", tmp_path)
    database = Database(tmp_path / "traffic.sqlite")
    session = database.start("Video", Path(video).name, None, "cpu")
    settings = Settings(vehicle_model=weights, image_size=320)
    pipeline = Pipeline(settings, "cpu", Detector(weights), database=database, session=session)
    job = VideoJob(video, "Video", pipeline, 320, export=True)
    job.start()
    job.thread.join(30)
    if job.thread.is_alive():
        job.stop.set()
        pytest.fail("Video worker did not finish in time.")
    view = job.snapshot()
    assert view["status"] == "Completed", view
    output = view["output"]
    assert output.suffix == ".mp4" and output.stat().st_size > 0
    playback = processor.cv2.VideoCapture(str(output))
    try:
        assert playback.read()[0]
    finally:
        playback.release()
    assert database.summaries()[0]["processing_status"] == "Completed"


def test_specialized_helmet_checkpoint():
    path = require("TRAFFIC_TEST_HELMET_WEIGHTS")
    assert Detector(path, {"helmet", "no_helmet"}).model.task == "detect"
