from core.counting_engine import CountingEngine
from models.vehicle_detector import Detection

CAR = Detection("car", 2, .9, 0, 0, 1, 1, 0, 1)


def test_line_crossing_is_finite_and_directional():
    counter = CountingEngine(line=[(.2, .5), (.8, .5)], direction="positive")
    assert counter.update(CAR, (.9, .2)) is None
    assert counter.update(CAR, (.9, .8)) is None
    assert counter.update(CAR, (.5, .2)) is None
    assert counter.update(CAR, (.5, .8)) == "positive"
    assert counter.update(CAR, (.5, .2)) is None
    assert counter.update(CAR, (.5, .8)) is None
    assert counter.totals["car"] == 1


def test_zone_entry_and_deduplication():
    counter = CountingEngine(zone=[(.2, .2), (.8, .2), (.8, .8), (.2, .8)])
    assert counter.update(CAR, (.1, .1)) is None
    assert counter.update(CAR, (.5, .5)) == "entry"
    assert counter.update(CAR, (.6, .6)) is None
    assert counter.update(CAR, (.9, .9)) is None
    assert counter.update(CAR, (.5, .5)) is None
