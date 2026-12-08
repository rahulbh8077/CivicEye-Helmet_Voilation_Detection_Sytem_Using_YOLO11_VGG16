from io import BytesIO

import cv2
import numpy as np
from PIL import Image, ImageOps


def decode(data):
    with Image.open(BytesIO(data), formats=["JPEG", "PNG", "WEBP"]) as image:
        rgb = np.asarray(ImageOps.exif_transpose(image).convert("RGB"))
    return cv2.cvtColor(rgb, cv2.COLOR_RGB2BGR)
