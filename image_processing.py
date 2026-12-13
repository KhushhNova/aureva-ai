
import cv2

# Load the image
image = cv2.imread("images/face.jpg.png")

# Check whether image loaded successfully
if image is None:
    print("Image not found!")
else:
    print("Image loaded successfully!")

    # Get image dimensions
    height, width, channels = image.shape

    print("Height:", height)
    print("Width:", width)
    print("Channels:", channels)

    # Display image
    # Resize image for display
height, width = image.shape[:2]

scale = min(800 / width, 600 / height, 1)

new_width = int(width * scale)
new_height = int(height * scale)

small_image = cv2.resize(image, (new_width, new_height))

# Display resized image
# Resize image for display
height, width = image.shape[:2]

scale = min(800 / width, 600 / height, 1)

new_width = int(width * scale)
new_height = int(height * scale)

small_image = cv2.resize(image, (new_width, new_height))

# Display resized image
cv2.imshow("GlowAI - Face Image", small_image)

cv2.waitKey(0)
cv2.destroyAllWindows()
