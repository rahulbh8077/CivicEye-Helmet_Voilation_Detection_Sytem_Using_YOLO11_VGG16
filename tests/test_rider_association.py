from core.rider_association import RiderAssociation
from models.vehicle_detector import Detection


def test_two_riders_and_nearby_pedestrian():
    bike = Detection("motorcycle", 3, .9, 20, 60, 110, 110, 0, 5)
    riders = [Detection("person", 0, .9, x, 20, x + 20, 100, 0, i)
              for i, x in enumerate((35, 75, 112), 1)]
    association = RiderAssociation()
    for frame in range(3):
        result = list(association.update(riders, [bike], frame))
        assert [match.rider.tracking_id for match in result if match.reliable] == [1, 2]
        assert all(match.vehicle.tracking_id == 5 for match in result)
