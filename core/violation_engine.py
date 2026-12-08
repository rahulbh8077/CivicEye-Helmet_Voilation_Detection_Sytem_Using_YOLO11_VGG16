from collections import deque

from core.rider_association import overlap
from models.helmet_detector import HelmetStatus


class ViolationEngine:
    def __init__(self, settings):
        self.settings = settings
        self.histories = {}
        self.confirmed = set()
        self.recent = []

    def update(self, association, status, confidence, box, tick, elapsed, present=()):
        rider = association.rider.tracking_id
        bike = association.vehicle.tracking_id
        if rider is None or bike is None:
            return HelmetStatus.UNKNOWN, False
        for key, (_, seen, _) in list(self.histories.items()):
            if tick - seen > self.settings.track_timeout:
                del self.histories[key]
        history, _, previous_bike = self.histories.get(
            rider, (deque(maxlen=self.settings.helmet_window), tick, bike))
        if previous_bike != bike:
            history.clear()
        if not association.reliable or box is None or (
            status == HelmetStatus.NO_HELMET and confidence < self.settings.no_helmet_confidence
        ):
            status = HelmetStatus.UNKNOWN
        history.append(status)
        self.histories[rider] = history, tick, bike
        if (status == HelmetStatus.UNKNOWN or
                history.count(status) < self.settings.confirmation_frames or
                history.count(status) <= history.count(
                    HelmetStatus.HELMET if status == HelmetStatus.NO_HELMET else HelmetStatus.NO_HELMET)):
            return HelmetStatus.UNKNOWN, False
        if status != HelmetStatus.NO_HELMET or rider in self.confirmed:
            return status, False
        self.recent = [event for event in self.recent
                       if elapsed - event[0] <= self.settings.cooldown_seconds]
        area = (box[2] - box[0]) * (box[3] - box[1])
        for _, prior, prior_tick, prior_rider in self.recent:
            if (prior_tick != tick and prior_rider not in present and area > 0
                    and overlap(box, prior) / area >= .75):
                self.confirmed.add(rider)
                return status, False
        self.recent.append((elapsed, box, tick, rider))
        self.confirmed.add(rider)
        return status, True
