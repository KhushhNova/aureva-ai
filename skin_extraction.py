import cv2
import mediapipe as mp
import numpy as np


def analyze_skin(image):

    height, width = image.shape[:2]

    mp_face_mesh = mp.solutions.face_mesh

    with mp_face_mesh.FaceMesh(
        static_image_mode=True,
        max_num_faces=1,
        refine_landmarks=True,
        min_detection_confidence=0.5,
    ) as face_mesh:

        rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
        results = face_mesh.process(rgb)

        if not results.multi_face_landmarks:
            return None, None

        landmarks = results.multi_face_landmarks[0]

        points = []

        for connection in mp_face_mesh.FACEMESH_FACE_OVAL:
            for index in connection:
                landmark = landmarks.landmark[index]

                points.append([int(landmark.x * width), int(landmark.y * height)])

        points = np.array(points, dtype=np.int32)
        hull = cv2.convexHull(points)

        face_mask = np.zeros((height, width), dtype=np.uint8)
        cv2.fillConvexPoly(face_mask, hull, 255)

        hsv = cv2.cvtColor(image, cv2.COLOR_BGR2HSV)

        lower_skin = np.array([0, 20, 50])
        upper_skin = np.array([25, 200, 255])

        skin_mask = cv2.inRange(hsv, lower_skin, upper_skin)

        final_mask = cv2.bitwise_and(skin_mask, face_mask)

        overlay = image.copy()
        overlay[final_mask > 0] = [80, 180, 230]

        highlighted = cv2.addWeighted(image, 0.65, overlay, 0.35, 0)

        return highlighted, final_mask


def analyze_skin_features(image, skin_mask):

    selected_pixels = skin_mask > 0

    if np.count_nonzero(selected_pixels) < 100:
        return None

    # Convert image into LAB colour space
    lab = cv2.cvtColor(image, cv2.COLOR_BGR2LAB)

    lightness = lab[:, :, 0]
    redness_channel = lab[:, :, 1]

    # 1. Average redness-related colour measurement
    redness_value = float(np.mean(redness_channel[selected_pixels]))

    # 2. Relative darker-area measurement
    skin_lightness = lightness[selected_pixels]

    median_lightness = np.median(skin_lightness)

    dark_threshold = median_lightness - 20

    dark_pixels = np.logical_and(selected_pixels, lightness < dark_threshold)

    dark_area_percentage = (
        np.count_nonzero(dark_pixels) / np.count_nonzero(selected_pixels)
    ) * 100

    # 3. Texture variation measurement
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)

    laplacian = cv2.Laplacian(gray, cv2.CV_64F)

    texture_value = float(np.var(laplacian[selected_pixels]))

    # 4. Uneven-looking tone measurement
    tone_variation = float(np.std(skin_lightness))

    return {
        "redness_indicator": round(redness_value, 2),
        "dark_area_percentage": round(dark_area_percentage, 2),
        "texture_variation": round(texture_value, 2),
        "tone_variation": round(tone_variation, 2),
    }
