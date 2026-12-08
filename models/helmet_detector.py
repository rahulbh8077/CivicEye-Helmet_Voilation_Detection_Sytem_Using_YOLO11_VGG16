from enum import Enum
from models.vehicle_detector import detections


class HelmetStatus(str, Enum):
    HELMET = "HELMET"
    NO_HELMET = "NO_HELMET"
    UNKNOWN = "UNKNOWN"


def classify(objects, settings):
    known = [item for item in objects if item.class_name in {"helmet", "no_helmet"}]
    if not known:
        return HelmetStatus.UNKNOWN, 0.
    best = max(known, key=lambda item: item.confidence)
    other = max((item.confidence for item in known if item.class_name != best.class_name), default=0.)
    if best.confidence - other >= .1:
        if best.class_name == "helmet" and best.confidence >= settings.helmet_confidence:
            return HelmetStatus.HELMET, best.confidence
        if best.class_name == "no_helmet" and best.confidence >= settings.no_helmet_confidence:
            return HelmetStatus.NO_HELMET, best.confidence
    return HelmetStatus.UNKNOWN, best.confidence


def infer(crop, model, device, settings):
    if crop is None or model is None:
        return HelmetStatus.UNKNOWN, 0.
    result = model.predict(crop, device, conf=settings.unknown_threshold, imgsz=settings.helmet_image_size)
    return classify(detections(result, 0), settings)
