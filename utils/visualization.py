def label(image, box, text, color):
    import cv2

    x1, y1, x2, y2 = map(int, box)
    cv2.rectangle(image, (x1, y1), (x2, y2), color, 2)
    cv2.putText(image, text, (x1, max(14, y1 - 5)), cv2.FONT_HERSHEY_SIMPLEX,
                .48, color, 2, cv2.LINE_AA)
