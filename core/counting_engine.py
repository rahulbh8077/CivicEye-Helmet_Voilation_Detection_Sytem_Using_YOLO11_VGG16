from collections import Counter


def side(point, start, end):
    return (end[0] - start[0]) * (point[1] - start[1]) - (end[1] - start[1]) * (point[0] - start[0])


def contains(point, polygon):
    x, y = point
    inside = False
    for (ax, ay), (bx, by) in zip(polygon, polygon[1:] + polygon[:1]):
        if (ay > y) != (by > y) and x < (bx - ax) * (y - ay) / (by - ay) + ax:
            inside = not inside
    return inside


class CountingEngine:
    def __init__(self, line=None, zone=None, direction="both"):
        self.line = line
        self.zone = zone
        self.direction = direction
        self.previous = {}
        self.counted = set()
        self.totals = Counter()

    def draw(self, image):
        if not (self.line or self.zone):
            return
        import cv2
        import numpy as np

        height, width = image.shape[:2]
        points = self.line or self.zone
        pixels = np.array([(round(x * (width - 1)), round(y * (height - 1))) for x, y in points],
                          dtype=np.int32)
        cv2.polylines(image, [pixels], bool(self.zone), (250, 190, 100), 2, cv2.LINE_AA)

    def update(self, vehicle, point):
        track = vehicle.tracking_id
        if track is None:
            return None
        prior = self.previous.get(track)
        event = "seen"
        if self.line:
            start, end = self.line
            current_side = side(point, start, end)
            if not current_side:
                return None
            self.previous[track] = point
            if prior is None:
                return None
            prior_side = side(prior, start, end)
            if prior_side * current_side >= 0 or side(start, prior, point) * side(end, prior, point) > 0:
                return None
            event = "positive" if current_side > 0 else "negative"
            if self.direction not in {"both", event}:
                return None
        elif self.zone:
            inside = contains(point, self.zone)
            self.previous[track] = inside
            if not inside or prior:
                return None
            event = "entry"
        key = track, event
        if key in self.counted:
            return None
        self.counted.add(key)
        self.totals[vehicle.class_name] += 1
        return event
