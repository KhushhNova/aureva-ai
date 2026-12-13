"""Approximate hair estimate: person pixels around the head that don't look like skin."""

import cv2
import mediapipe as mp
import numpy as np
from face_utils import get_landmarks


def analyze_hair(image_rgb):
    points = get_landmarks(image_rgb)
    if points is None:
        return None, None
    h, w = image_rgb.shape[:2]
    x_min, y_min = points.min(axis=0)
    x_max, y_max = points.max(axis=0)
    fw, fh = x_max - x_min, y_max - y_min
    with mp.solutions.selfie_segmentation.SelfieSegmentation(model_selection=0) as seg:
        person = seg.process(image_rgb).segmentation_mask > 0.6

    ycc = cv2.cvtColor(image_rgb, cv2.COLOR_RGB2YCrCb).astype(np.float32)
    cx, cy = points[50].astype(int)
    patch = ycc[max(0, cy - 8) : cy + 8, max(0, cx - 8) : cx + 8].reshape(-1, 3)
    if patch.size == 0:
        return None, None
    skin = np.median(patch, axis=0)
    skin_like = (
        (np.abs(ycc[..., 1] - skin[1]) < 12)
        & (np.abs(ycc[..., 2] - skin[2]) < 12)
        & (np.abs(ycc[..., 0] - skin[0]) < 55)
    )

    face = np.zeros((h, w), np.uint8)
    cv2.fillConvexPoly(face, cv2.convexHull(points.astype(np.int32)), 1)
    area = np.zeros((h, w), bool)
    area[
        max(0, int(y_min - 0.6 * fh)) : int(min(h, y_max)),
        max(0, int(x_min - 0.5 * fw)) : int(min(w, x_max + 0.5 * fw)),
    ] = True
    hair = area & person & ~skin_like & (face == 0)
    if hair.sum() < 0.03 * fw * fh:
        return None, None
    upper = hair.copy()

    # Follow long hair downwards: keep pixels coloured like the hair on top of the head
    lab = cv2.cvtColor(image_rgb, cv2.COLOR_RGB2LAB).astype(np.float32)
    top = hair.copy()
    top[int(y_min + 0.15 * fh) :] = False
    if top.sum() > 200:
        diff = np.abs(lab - np.median(lab[top], axis=0))
        similar = (diff[..., 0] < 30) & (diff[..., 1] < 9) & (diff[..., 2] < 9)
        long_area = np.zeros((h, w), bool)
        long_area[
            int(max(0, y_min - 0.6 * fh)) : int(min(h, y_max + 1.5 * fh)),
            int(max(0, x_min - 0.8 * fw)) : int(min(w, x_max + 0.8 * fw)),
        ] = True
        found = (hair | (long_area & similar & person & (face == 0))).astype(np.uint8)
        labels = cv2.connectedComponents(found)[1]
        hair = np.isin(labels, np.unique(labels[top])) & (found == 1)

    gray = cv2.cvtColor(image_rgb, cv2.COLOR_RGB2GRAY)
    kernel = np.ones((9, 9), np.uint8)
    inner = cv2.erode(hair.astype(np.uint8), kernel).astype(bool)
    outline = cv2.dilate(hair.astype(np.uint8), kernel).astype(bool) & ~inner
    hsv = cv2.cvtColor(image_rgb, cv2.COLOR_RGB2HSV)
    glossy = (hsv[..., 2] > 170) & (hsv[..., 1] < 70)
    edges = cv2.Canny(gray, 50, 120) > 0
    shown = image_rgb.copy()
    shown[~hair] = (shown[~hair] * 0.2).astype(np.uint8)
    return shown, {
        "shine": round(float(glossy[inner].mean() * 100), 1) if inner.any() else 0,
        "volume": round(float(hair.sum() / face.sum()), 2),
        "texture": round(float(edges[inner].mean() * 100), 1) if inner.any() else 0,
        "frizz": round(float(edges[outline].mean() * 100), 1),
        "fill": round(
            float(upper.sum() / max(1, (area & person & (face == 0)).sum()) * 100), 1
        ),
    }
