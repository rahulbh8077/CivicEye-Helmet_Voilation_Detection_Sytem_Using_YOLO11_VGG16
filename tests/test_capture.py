from types import SimpleNamespace

import numpy as np

from core import video_processor
from core.video_processor import VideoJob, open_capture


class Capture:
    def __init__(self, frames=()):
        self.frames = iter(frames)
        self.released = False

    def isOpened(self):
        return not self.released

    def get(self, property_id):
        return 25 if property_id == video_processor.cv2.CAP_PROP_FPS else 0

    def read(self):
        image = next(self.frames, None)
        return image is not None, image

    def release(self):
        self.released = True


def test_rtsp_open_sets_bounded_native_timeouts(monkeypatch):
    calls = []
    capture = Capture()
    monkeypatch.setattr(video_processor.cv2, "VideoCapture",
                        lambda *args: calls.append(args) or capture)
    source = "rtsp://example.invalid/stream"
    assert open_capture(source, "RTSP") is capture
    assert calls == [(source, video_processor.cv2.CAP_FFMPEG, [
        video_processor.cv2.CAP_PROP_OPEN_TIMEOUT_MSEC, 5000,
        video_processor.cv2.CAP_PROP_READ_TIMEOUT_MSEC, 5000])]


def test_webcam_worker_releases_capture_on_stop(monkeypatch):
    frame = np.zeros((30, 20, 3), dtype=np.uint8)
    capture = Capture([frame])
    finished = []
    device = "cpu"
    database = SimpleNamespace(finish=lambda *args: finished.append(args))
    pipeline = SimpleNamespace(database=database, session=4, device=device,
                               settings=SimpleNamespace(frame_skip=1))

    def process(image, frame_number, elapsed, original):
        assert original is frame
        job.stop.set()
        return SimpleNamespace(image=image)

    pipeline.process = process
    job = VideoJob(7, "Webcam", pipeline, limit=30)

    def fake_open(source, kind):
        assert (source, kind) == (7, "Webcam")
        return capture

    monkeypatch.setattr(video_processor, "open_capture", fake_open)
    job.start()
    job.thread.join(5)
    assert not job.thread.is_alive()
    assert capture.released
    assert job.snapshot()["status"] == "Stopped"
    assert finished == [(4, "Stopped", device)]
