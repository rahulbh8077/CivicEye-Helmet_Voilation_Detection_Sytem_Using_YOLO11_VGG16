from collections import Counter

import numpy as np

from core.detection_pipeline import FrameResult
from dashboard.video_analysis import comparison_preview, prediction_rows


def test_comparison_preview_keeps_fixed_canvas_for_portrait_and_landscape():
    for shape in ((900, 400, 3), (400, 900, 3)):
        preview = comparison_preview(np.zeros(shape, dtype=np.uint8))
        assert preview.shape == (360, 640, 3)


def test_prediction_record_contains_actual_vehicle_and_rider_results():
    result = FrameResult(np.zeros((20, 20, 3), dtype=np.uint8), Counter({"motorcycle": 2}),
                         [{"rider": None, "motorcycle": None, "association": .91,
                           "reliable": True, "helmet": "NO_HELMET", "confidence": .84}],
                         0, Counter())
    rows = prediction_rows("road.jpg", result)
    assert rows[0]["Prediction"] == "motorcycle" and rows[0]["Count"] == 2
    assert rows[1]["Prediction"] == "NO_HELMET"
    assert "human review" in rows[1]["Review"]
