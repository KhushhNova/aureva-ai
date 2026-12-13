import cv2
import mediapipe as mp
import numpy as np


def detect_facial_landmarks(image_rgb):

    # Initialize MediaPipe Face Mesh
    mp_face_mesh = mp.solutions.face_mesh
    mp_drawing = mp.solutions.drawing_utils

    # Make a copy of uploaded image
    annotated_image = image_rgb.copy()

    with mp_face_mesh.FaceMesh(
        static_image_mode=True,
        max_num_faces=1,
        refine_landmarks=True,
        min_detection_confidence=0.5,
    ) as face_mesh:

        # Detect facial landmarks
        results = face_mesh.process(image_rgb)

        if results.multi_face_landmarks:

            for face_landmarks in results.multi_face_landmarks:

                # Draw facial mesh
                mp_drawing.draw_landmarks(
                    image=annotated_image,
                    landmark_list=face_landmarks,
                    connections=mp_face_mesh.FACEMESH_TESSELATION,
                )

            return annotated_image, True

        return annotated_image, False
