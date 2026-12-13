import cv2
import mediapipe as mp
import numpy as np


def _looks_human(image_rgb, points):
    """Reject pets, objects and odd shapes that the face model sometimes accepts."""
    width = np.linalg.norm(points[454] - points[234])
    height = np.linalg.norm(points[152] - points[10])
    eyes = np.linalg.norm(points[263] - points[33])
    if (
        width < 40
        or not 1.0 <= height / width <= 1.7
        or not 0.5 <= eyes / width <= 0.85
    ):
        return False
    ycc = cv2.cvtColor(image_rgb, cv2.COLOR_RGB2YCrCb)
    tones = []
    for index in (151, 50, 280):  # forehead and both cheeks must look like skin
        x, y = points[index].astype(int)
        patch = ycc[max(0, y - 6) : y + 6, max(0, x - 6) : x + 6].reshape(-1, 3)
        if patch.size == 0:
            return False
        tones.append(np.median(patch, axis=0))
    cr, cb = np.array(tones)[:, 1], np.array(tones)[:, 2]
    return bool(
        (cr > 128).all()
        and (cr < 180).all()
        and (cb > 70).all()
        and (cb < 132).all()
        and np.ptp(cr) < 14
        and np.ptp(cb) < 14
    )


def get_landmarks(image_rgb):
    """Return face landmarks as pixel points, or None if no human face is found."""
    with mp.solutions.face_mesh.FaceMesh(
        static_image_mode=True,
        max_num_faces=1,
        refine_landmarks=True,
        min_detection_confidence=0.9,
    ) as mesh:
        result = mesh.process(image_rgb)
    if not result.multi_face_landmarks:
        return None
    h, w = image_rgb.shape[:2]
    points = np.array(
        [(p.x * w, p.y * h) for p in result.multi_face_landmarks[0].landmark]
    )
    return points if _looks_human(image_rgb, points) else None
