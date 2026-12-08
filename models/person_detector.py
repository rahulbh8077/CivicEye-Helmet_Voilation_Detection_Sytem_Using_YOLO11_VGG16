from models.vehicle_detector import VEHICLES


def split_detections(objects):
    return ([item for item in objects if item.class_name in VEHICLES],
            [item for item in objects if item.class_name == "person"])
