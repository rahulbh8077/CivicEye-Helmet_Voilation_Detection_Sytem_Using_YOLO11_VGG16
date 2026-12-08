from collections import Counter
from dataclasses import dataclass

from config.settings import ROOT
from core.counting_engine import CountingEngine
from core.event_manager import save_evidence
from core.rider_association import RiderAssociation
from core.violation_engine import ViolationEngine
from models.head_detector import head_crop
from models.helmet_detector import HelmetStatus, infer
from models.person_detector import split_detections
from models.tracker import Tracker
from models.vehicle_detector import detections
from utils.visualization import label

COLORS = {"HELMET": (85, 211, 110), "NO_HELMET": (65, 70, 255), "UNKNOWN": (25, 205, 245)}


@dataclass
class FrameResult:
    image: object
    vehicles: Counter
    riders: list
    violations: int
    rider_totals: Counter


class Pipeline:
    def __init__(self, settings, device, vehicle, helmet=None, head=None, database=None,
                 session=None, counting=None):
        self.settings = settings
        self.device = device
        self.vehicle, self.helmet, self.head = vehicle, helmet, head
        self.database, self.session = database, session
        self.tracker = Tracker(settings.track_timeout, settings.tracker) if session is not None else None
        self.counting = counting or CountingEngine()
        self.association = RiderAssociation(settings.track_timeout)
        self.violation = ViolationEngine(settings)
        self.rider_status = {}
        self.saved_status = {}
        self.saved_vehicles = set()
        self.violations = 0
        self.tick = 0

    def _predict(self, image):
        result = self.vehicle.predict(image, self.device, conf=self.settings.vehicle_confidence,
                                      iou=self.settings.iou, imgsz=self.settings.image_size)
        return result

    def _on_device(self, run, *args):
        import torch

        try:
            return run(*args)
        except (RuntimeError, AssertionError) as error:
            if self.device == "cpu" or not any(token in str(error).lower() for token in
                                                ("cuda", "out of memory", "cudnn", "cublas")):
                raise
            self.device = "cpu"
            try:
                torch.cuda.empty_cache()
            except RuntimeError:
                pass
            return run(*args)

    def _classify(self, image, person):
        crop = head_crop(image, person, self.head, self.device)
        status, confidence = infer(crop[0] if crop else None, self.helmet, self.device, self.settings)
        return status, confidence, crop[1] if crop else None

    def process(self, image, frame=0, elapsed=0., original=None):
        result = self._on_device(self._predict, image)
        if self.tracker is not None:
            result = self.tracker.update(result, image)
        vehicles, people = split_detections(detections(result, frame))
        self.tick += 1
        annotated = image.copy()
        height, width = image.shape[:2]
        self.counting.draw(annotated)
        counts, rider_rows, violations, visible, observed = [], [], [], [], []
        for vehicle in vehicles:
            label(annotated, vehicle.box, self.caption(vehicle), (249, 153, 60))
            if self.tracker and vehicle.tracking_id is not None:
                if vehicle.tracking_id not in self.saved_vehicles or self.tick % 30 == 0:
                    self.saved_vehicles.add(vehicle.tracking_id)
                    observed.append(vehicle)
                x, y = vehicle.center
                event = self.counting.update(vehicle, (x / width, y / height))
                if event:
                    counts.append((vehicle, event))
        associations = list(self.association.update(people, vehicles, self.tick))
        present = {person.tracking_id for person in people}
        for association in associations:
            person, bike = association.rider, association.vehicle
            status, confidence, region = HelmetStatus.UNKNOWN, 0., None
            if self.helmet and association.reliable:
                status, confidence, region = self._on_device(self._classify, image, person)
            confirmed = False
            if self.tracker:
                status, confirmed = self.violation.update(
                    association, status, confidence, region, self.tick, elapsed, present)
                if person.tracking_id is not None and bike.tracking_id is not None and association.reliable:
                    key = person.tracking_id
                    if key not in self.rider_status or status != HelmetStatus.UNKNOWN:
                        self.rider_status[key] = status.value
                    state = bike.tracking_id, self.rider_status[key]
                    if self.saved_status.get(key) != state or self.tick % 30 == 0:
                        rider_rows.append((key, bike.tracking_id, status.value, confidence))
                        self.saved_status[key] = state
            label(annotated, person.box, f"{self.caption(person)} {status.value} {confidence:.2f}", COLORS[status.value])
            if region:
                label(annotated, region, status.value, COLORS[status.value])
            visible.append({"rider": person.tracking_id, "motorcycle": bike.tracking_id,
                            "association": round(association.confidence, 2),
                            "reliable": association.reliable, "helmet": status.value,
                            "confidence": round(confidence, 2)})
            if confirmed:
                violations.append((bike, person, region, confidence))
        rows = []
        try:
            for bike, person, region, confidence in violations:
                path = None
                if self.database and self.settings.evidence_enabled:
                    from database.db_manager import now

                    source = image if original is None else original
                    marked = source.copy()
                    scale_x, scale_y = source.shape[1] / width, source.shape[0] / height

                    def scaled(box):
                        x1, y1, x2, y2 = box
                        return x1 * scale_x, y1 * scale_y, x2 * scale_x, y2 * scale_y

                    label(marked, scaled(bike.box), self.caption(bike), (249, 153, 60))
                    label(marked, scaled(person.box), self.caption(person), COLORS["NO_HELMET"])
                    label(marked, scaled(region), f"NO_HELMET {confidence:.2f}", COLORS["NO_HELMET"])
                    label(marked, (2, 18, 2, 18), now(), COLORS["NO_HELMET"])
                    path = save_evidence(source, marked, self.session, person.tracking_id)
                rows.append((bike.tracking_id, person.tracking_id, confidence, path))
            if self.database and (counts or rider_rows or rows or observed):
                self.database.record(self.session, frame, counts, rider_rows, rows, observed)
        except Exception:
            for _, _, _, path in rows:
                if path:
                    (ROOT / path).unlink(missing_ok=True)
            raise
        self.violations += len(rows)
        totals = self.counting.totals if self.tracker else Counter(v.class_name for v in vehicles)
        return FrameResult(annotated, totals.copy(), visible, self.violations, Counter(self.rider_status.values()))

    @staticmethod
    def caption(item):
        identifier = f" #{item.tracking_id}" if item.tracking_id is not None else ""
        return f"{item.class_name}{identifier} {item.confidence:.2f}"
