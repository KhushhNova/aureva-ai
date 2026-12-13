import cv2
import mediapipe as mp
import numpy as np


def detect_skin_regions(image_rgb):

    image = image_rgb.copy()

    height, width, _ = image.shape

    mp_face_mesh = mp.solutions.face_mesh

    with mp_face_mesh.FaceMesh(
        static_image_mode=True,
        max_num_faces=1,
        refine_landmarks=True,
        min_detection_confidence=0.5,
    ) as face_mesh:

        results = face_mesh.process(image)

        if not results.multi_face_landmarks:
            return image, None

        landmarks = results.multi_face_landmarks[0].landmark

        # Get approximate face boundaries
        x_points = [int(point.x * width) for point in landmarks]
        y_points = [int(point.y * height) for point in landmarks]

        x_min = max(0, min(x_points))
        x_max = min(width, max(x_points))

        y_min = max(0, min(y_points))
        y_max = min(height, max(y_points))

        face_width = x_max - x_min
        face_height = y_max - y_min

        if face_width <= 0 or face_height <= 0:
            return image, None

        # Approximate facial regions
        regions = {
            "Forehead": (0.25, 0.00, 0.75, 0.25),
            "Left Cheek": (0.05, 0.35, 0.45, 0.68),
            "Right Cheek": (0.55, 0.35, 0.95, 0.68),
            "Nose": (0.35, 0.25, 0.65, 0.70),
            "Chin": (0.25, 0.72, 0.75, 0.98),
        }

        region_results = {}

        for name, coordinates in regions.items():

            x1 = int(x_min + coordinates[0] * face_width)
            y1 = int(y_min + coordinates[1] * face_height)

            x2 = int(x_min + coordinates[2] * face_width)
            y2 = int(y_min + coordinates[3] * face_height)

            cv2.rectangle(image, (x1, y1), (x2, y2), (230, 190, 130), 2)

            cv2.putText(
                image,
                name,
                (x1, max(20, y1 - 8)),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.45,
                (255, 255, 255),
                1,
            )

            region_results[name] = (x1, y1, x2, y2)

        return image, region_results
