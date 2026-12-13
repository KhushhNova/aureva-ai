
import numpy as np

# Creating a small image with 2 rows and 3 columns
image = np.array([
    [[255, 0, 0], [0, 255, 0], [0, 0, 255]],
    [[255, 255, 255], [0, 0, 0], [255, 255, 0]]
])

print(image)
print("Image shape:", image.shape)
