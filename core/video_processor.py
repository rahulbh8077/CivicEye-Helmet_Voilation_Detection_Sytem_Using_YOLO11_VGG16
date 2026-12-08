import atexit
from pathlib import Path
from threading import Event, Lock, Thread
from time import monotonic
from uuid import uuid4
from weakref import WeakSet

import cv2

from config.settings import ROOT


_ACTIVE_JOBS = WeakSet()
_ACTIVE_LOCK = Lock()


@atexit.register
def stop_active_jobs():
    with _ACTIVE_LOCK:
        jobs = list(_ACTIVE_JOBS)
    deadline = monotonic() + 8
    for job in jobs:
        job.stop.set()
    for job in jobs:
        job.thread.join(max(0, deadline - monotonic()))


class CaptureError(RuntimeError):
    pass


def open_capture(source, kind):
    if kind == "RTSP":
        capture = cv2.VideoCapture(source, cv2.CAP_FFMPEG, [
            cv2.CAP_PROP_OPEN_TIMEOUT_MSEC, 5000, cv2.CAP_PROP_READ_TIMEOUT_MSEC, 5000])
    else:
        capture = cv2.VideoCapture(source)
    if not capture.isOpened():
        capture.release()
        raise CaptureError("Could not open the selected source.")
    return capture


def resize(image, limit):
    height, width = image.shape[:2]
    factor = min(1, limit / max(height, width))
    size = max(2, int(width * factor) // 2 * 2), max(2, int(height * factor) // 2 * 2)
    return cv2.resize(image, size, interpolation=cv2.INTER_AREA) if size != (width, height) else image


class VideoJob:
    def __init__(self, source, kind, pipeline, limit, export=False, temporary=None,
                 frame_interval=None, crop=None):
        self.source, self.kind, self.pipeline = source, kind, pipeline
        self.limit, self.export, self.temporary = limit, export, temporary
        self.frame_interval = frame_interval or pipeline.settings.frame_skip
        self.crop = crop
        self.output = None
        self.stop = Event()
        self.lock = Lock()
        self.view = {"status": "Connecting"}
        self.last_poll = monotonic()
        self.thread = Thread(target=self._work, daemon=True)

    def start(self):
        with _ACTIVE_LOCK:
            self.thread.start()
            _ACTIVE_JOBS.add(self)

    def snapshot(self):
        with self.lock:
            self.last_poll = monotonic()
            return self.view.copy()

    def _publish(self, **values):
        with self.lock:
            self.view.update(values)

    def _work(self):
        capture = writer = None
        output = size = None
        frame = processed = 0
        status = "Failed"
        start = monotonic()
        try:
            capture = open_capture(self.source, self.kind)
            fps = capture.get(cv2.CAP_PROP_FPS)
            fps = fps if 0 < fps <= 240 else 25.
            total = int(capture.get(cv2.CAP_PROP_FRAME_COUNT))
            while not self.stop.is_set():
                if monotonic() - self.last_poll > 45:
                    self.stop.set()
                    break
                ok, image = capture.read()
                if not ok:
                    if self.kind == "RTSP":
                        capture.release()
                        self._publish(status="Reconnecting")
                        for attempt in range(3):
                            if self.stop.wait(2 ** attempt):
                                break
                            try:
                                capture = open_capture(self.source, self.kind)
                                break
                            except CaptureError:
                                continue
                        if capture.isOpened() or self.stop.is_set():
                            continue
                        raise CaptureError("The camera could not be reconnected.")
                    if not processed or self.kind == "Webcam":
                        raise CaptureError("The source did not provide a readable frame.")
                    break
                frame += 1
                if (frame - 1) % self.frame_interval:
                    continue
                if self.crop:
                    height, width = image.shape[:2]
                    left, top, right, bottom = self.crop
                    image = image[round(top * height):round(bottom * height),
                                  round(left * width):round(right * width)]
                elapsed = frame / fps if self.kind == "Video" else monotonic() - start
                result = self.pipeline.process(resize(image, self.limit), frame, elapsed, original=image)
                processed += 1
                if self.export:
                    if writer is None:
                        from imageio_ffmpeg import write_frames

                        output = ROOT / "data/output" / f"{uuid4().hex}.mp4"
                        output.parent.mkdir(parents=True, exist_ok=True)
                        size = result.image.shape[1::-1]
                        writer = write_frames(str(output), size, pix_fmt_in="bgr24",
                                              fps=fps / self.frame_interval,
                                              codec="libx264", macro_block_size=2, ffmpeg_log_level="error",
                                              ffmpeg_timeout=10, output_params=["-movflags", "+faststart"])
                        writer.send(None)
                    video_frame = result.image
                    if video_frame.shape[1::-1] != size:
                        video_frame = cv2.resize(video_frame, size)
                    writer.send(video_frame)
                self._publish(status="Running", result=result, frame=frame,
                              progress=min(1., frame / total) if total > 0 else None,
                              fps=processed / max(.01, monotonic() - start))
            status = "Stopped" if self.stop.is_set() else "Completed"
        except CaptureError as error:
            self._publish(error=str(error))
        except Exception as error:
            from utils.logger import log_failure

            log_failure("Video processing", error)
            self._publish(error=f"Processing failed ({type(error).__name__}). Check the input and model configuration.")
        finally:
            if capture is not None:
                capture.release()
            if writer is not None:
                try:
                    writer.close()
                    if not output.is_file() or not output.stat().st_size:
                        raise OSError("The encoder produced no video.")
                    self.output = output
                except (OSError, RuntimeError):
                    status = "Failed"
                    self._publish(error="Could not encode the annotated MP4.")
                    output.unlink(missing_ok=True)
            if self.kind == "RTSP":
                self.source = None
            if self.temporary:
                Path(self.temporary).unlink(missing_ok=True)
            try:
                self.pipeline.database.finish(self.pipeline.session, status, self.pipeline.device)
            except Exception as error:
                from utils.logger import log_failure

                log_failure("Session finalization", error)
                status = "Failed"
                self._publish(error="Could not finalize the database session.")
            self._publish(status=status, output=self.output)
            with _ACTIVE_LOCK:
                _ACTIVE_JOBS.discard(self)
