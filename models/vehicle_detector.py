from dataclasses import dataclass
from threading import RLock

from config.settings import ROOT

VEHICLES = {"bicycle", "car", "motorcycle", "bus", "truck"}
COCO_MODELS = {"yolo11n.pt", "yolo11s.pt", "yolo11m.pt"}


@dataclass(frozen=True)
class Detection:
    class_name: str
    class_id: int
    confidence: float
    x1: float
    y1: float
    x2: float
    y2: float
    frame_number: int
    tracking_id: int | None = None

    @property
    def center(self):
        return (self.x1 + self.x2) / 2, (self.y1 + self.y2) / 2

    @property
    def box(self):
        return self.x1, self.y1, self.x2, self.y2


def detections(result, frame_number):
    if result.boxes is None:
        return []
    return [
        Detection(str(result.names[int(box.cls.item())]).lower(), int(box.cls.item()),
                  float(box.conf.item()), *map(float, box.xyxy[0].tolist()),
                  frame_number, int(box.id.item()) if box.id is not None else None)
        for box in result.boxes
    ]


class Detector:
    def __init__(self, name, expected=None):
        from ultralytics import YOLO

        path = ROOT / name
        if not path.is_file() and name not in COCO_MODELS:
            raise FileNotFoundError(f"Model file is missing: {name}")
        self.model = YOLO(str(path) if path.is_file() else name, task="detect")
        if self.model.task != "detect" or (expected and not expected <= set(self.model.names.values())):
            raise ValueError(f"Unexpected model task or labels: {name}")
        self.lock = RLock()
        self.predictor_device = None

    def predict(self, image, device, **kwargs):
        import torch

        with self.lock, torch.inference_mode():
            if self.predictor_device != device:
                self.model.predictor = None
                self.predictor_device = device
            return self.model.predict(image, device=device, verbose=False, **kwargs)[0]
