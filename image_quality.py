import cv2
import numpy as np


def check_image_quality(image_rgb):
    gray = cv2.cvtColor(image_rgb, cv2.COLOR_RGB2GRAY)
    height, width = gray.shape
    # Fixed width, so sharpness is comparable between cameras
    small = cv2.resize(gray, (600, max(1, int(600 * height / width))))
    sharpness = float(cv2.Laplacian(small, cv2.CV_64F).var())
    brightness = float(gray.mean())
    issues = []
    if sharpness < 30:
        issues.append("Image may be blurry.")
    if brightness < 60:
        issues.append("Image is too dark.")
    elif brightness > 210:
        issues.append("Image is too bright.")
    if min(width, height) < 300:
        issues.append("Image resolution is too low.")
    return {"quality": "Needs Improvement" if issues else "Good",
            "sharpness": round(sharpness, 1), "brightness": round(brightness, 1),
            "issues": issues}
