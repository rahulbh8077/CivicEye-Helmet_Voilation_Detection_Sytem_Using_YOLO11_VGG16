from threading import Lock
from types import SimpleNamespace

import numpy as np

_ID_LOCK = Lock()


class Tracker:
    """Keep class-specific ByteTrack state and one ID sequence per source."""

    def __init__(self, timeout, config="bytetrack.yaml", min_confidence=None):
        from ultralytics.trackers.basetrack import BaseTrack
        from ultralytics.trackers.byte_tracker import BYTETracker
        from ultralytics.utils import YAML
        from ultralytics.utils.checks import check_yaml

        options = YAML.load(check_yaml(config))
        if options.get("tracker_type") != "bytetrack":
            raise ValueError("Select a ByteTrack configuration.")
        options["track_buffer"] = timeout
        if min_confidence is not None:
            threshold = max(.1, min(.25, float(min_confidence)))
            options["track_high_thresh"] = threshold
            options["new_track_thresh"] = threshold
        self.options = SimpleNamespace(**options)
        self.base = BaseTrack
        self.engine_type = BYTETracker
        self.engines = {}
        self.next_id = 0
        self.global_ids = {}
        self.next_global_id = 0

    def update(self, result, image):
        if result.boxes is None:
            return result
        boxes = result.boxes.cpu().numpy()
        tracks, indices = [], []
        with _ID_LOCK:
            original = self.base._count
            self.base._count = self.next_id
            try:
                for cls in sorted(set(boxes.cls.astype(int)) | self.engines.keys()):
                    if cls not in self.engines:
                        count = self.base._count
                        self.engines[cls] = self.engine_type(args=self.options)
                        self.base._count = count
                    matching = np.flatnonzero(boxes.cls == cls)
                    found = self.engines[cls].update(boxes[matching], image)
                    if len(found):
                        for track in found:
                            key = cls, int(track[4])
                            if key not in self.global_ids:
                                self.next_global_id += 1
                                self.global_ids[key] = self.next_global_id
                            track[4] = self.global_ids[key]
                        tracks.append(found[:, :-1])
                        indices.extend(matching[found[:, -1].astype(int)])
                self.next_id = self.base._count
            finally:
                self.base._count = original
        indexed = result[np.asarray(indices, dtype=int)]
        if tracks:
            indexed.update(boxes=np.concatenate(tracks))
        return indexed
