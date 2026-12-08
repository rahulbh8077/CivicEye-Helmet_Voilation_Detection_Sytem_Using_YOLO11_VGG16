from models.vehicle_detector import detections


def head_crop(image, person, model, device):
    import cv2

    height, width = image.shape[:2]
    x1, y1, x2, bottom = map(int, person.box)
    y2 = min(height, y1 + int(.32 * (bottom - y1)))
    if y1 <= 0 or x1 <= 0 or x2 >= width or min(y2 - y1, x2 - x1) < 18:
        return None
    upper = image[y1:y2, x1:x2]
    if model is not None:
        heads = [item for item in detections(model.predict(upper, device, conf=.5), 0)
                 if item.class_name == "head"]
        if not heads:
            return None
        a, b, c, d = map(int, max(heads, key=lambda item: item.confidence).box)
        x1, y1, x2, y2 = x1 + a, y1 + b, x1 + c, y1 + d
        upper = image[y1:y2, x1:x2]
    if min(upper.shape[:2]) < 18 or cv2.Laplacian(
        cv2.cvtColor(upper, cv2.COLOR_BGR2GRAY), cv2.CV_64F
    ).var() < 30:
        return None
    return upper, (x1, y1, x2, y2)
