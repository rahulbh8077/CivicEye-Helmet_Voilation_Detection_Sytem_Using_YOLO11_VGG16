from dataclasses import dataclass
from models.vehicle_detector import Detection


@dataclass(frozen=True)
class Association:
    rider: Detection
    vehicle: Detection
    confidence: float
    reliable: bool


def overlap(left, right):
    return max(0, min(left[2], right[2]) - max(left[0], right[0])) * max(
        0, min(left[3], right[3]) - max(left[1], right[1]))


class RiderAssociation:
    def __init__(self, timeout=30):
        self.previous = {}
        self.timeout = timeout

    def update(self, people, vehicles, frame):
        self.previous = {rider: state for rider, state in self.previous.items()
                         if frame - state[1] <= self.timeout}
        bikes = [vehicle for vehicle in vehicles if vehicle.class_name == "motorcycle"]
        for person in people:
            x1, y1, x2, y2 = person.box
            lower = x1, (y1 + y2) / 2, x2, y2
            area = (x2 - x1) * (y2 - y1) / 2
            if area <= 0:
                continue
            candidates = []
            for bike in bikes:
                ratio = overlap(lower, bike.box) / area
                if ratio < .18 or y1 >= bike.y1 or y2 > bike.y2 + .15 * (y2 - y1):
                    continue
                previous = self.previous.get(person.tracking_id)
                stable = previous is not None and previous[0] == bike.tracking_id
                candidates.append((min(1., ratio + .12 * stable), bike))
            if candidates:
                candidates.sort(key=lambda candidate: candidate[0], reverse=True)
                score, bike = candidates[0]
                reliable = score >= .40 and (len(candidates) == 1 or score - candidates[1][0] >= .10)
                if reliable and person.tracking_id is not None and bike.tracking_id is not None:
                    self.previous[person.tracking_id] = bike.tracking_id, frame
                yield Association(person, bike, score, reliable)
