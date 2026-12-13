
import cv2
import mediapipe as mp

# Load image
image = cv2.imread("images/face.jpg.png")

if image is None:
    print("Image not found!")
    exit()

# Initialize MediaPipe Face Detection
mp_face_detection = mp.solutions.face_detection

with mp_face_detection.FaceDetection(
    model_selection=1,
    min_detection_confidence=0.5
) as face_detection:

    # OpenCV uses BGR, MediaPipe expects RGB
    rgb_image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)

    # Detect faces
    results = face_detection.process(rgb_image)

    if results.detections:
        print("Face detected!")

        for detection in results.detections:

            # Get face location
            box = detection.location_data.relative_bounding_box

            height, width, _ = image.shape

            x = int(box.xmin * width)
            y = int(box.ymin * height)
            w = int(box.width * width)
            h = int(box.height * height)

            # Draw rectangle around face
            cv2.rectangle(
                image,
                (x, y),
                (x + w, y + h),
                (0, 255, 0),
                3
            )

    else:
        print("No face detected!")

# Resize image for display
height, width = image.shape[:2]
scale = min(800 / width, 600 / height, 1)

image = cv2.resize(
    image,
    (int(width * scale), int(height * scale))
)

cv2.imshow("GlowAI - Face Detection", image)
cv2.waitKey(0)
cv2.destroyAllWindows()
