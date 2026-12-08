import numpy as np


def test_persistent_tracking_ids():
    from ultralytics.engine.results import Results
    from models.tracker import Tracker
    from models.vehicle_detector import detections

    frame = np.zeros((128, 128, 3), dtype=np.uint8)
    tracker = Tracker(30)

    def sample(x):
        import torch

        return Results(frame, "test", {2: "car"}, boxes=torch.tensor([[x, 10., x + 45, 60., .95, 2.]]))

    first = detections(tracker.update(sample(10), frame), 1)
    independent = Tracker(30)
    other = detections(independent.update(sample(70), frame), 1)
    second = detections(tracker.update(sample(11), frame), 2)
    assert first[0].tracking_id == second[0].tracking_id == other[0].tracking_id == 1


def test_track_ids_are_unique_across_vehicle_classes():
    import torch
    from ultralytics.engine.results import Results

    from models.tracker import Tracker
    from models.vehicle_detector import detections

    frame = np.zeros((160, 160, 3), dtype=np.uint8)
    boxes = torch.tensor([[10., 10., 60., 90., .95, 2.],
                          [80., 10., 130., 90., .95, 3.]])
    result = Results(frame, "test", {2: "car", 3: "motorcycle"}, boxes=boxes)
    tracked = detections(Tracker(30).update(result, frame), 1)
    assert {item.class_name for item in tracked} == {"car", "motorcycle"}
    assert len({item.tracking_id for item in tracked}) == 2
