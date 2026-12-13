"""Two small classic-ML features. Neither is trained on a skin dataset."""

import cv2
import numpy as np
from sklearn.cluster import KMeans
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from products import CATALOG


def skin_tone(image_rgb, points):
    """K-Means groups the forehead and cheek pixels and keeps the main colour."""
    pixels = []
    for index in (151, 50, 280):
        x, y = points[index].astype(int)
        pixels.append(
            image_rgb[max(0, y - 8) : y + 8, max(0, x - 8) : x + 8].reshape(-1, 3)
        )
    rgb = np.vstack(pixels).astype(np.uint8)
    if len(rgb) < 60:
        return None
    lab = (
        cv2.cvtColor(rgb.reshape(-1, 1, 3), cv2.COLOR_RGB2LAB)
        .reshape(-1, 3)
        .astype(float)
    )
    model = KMeans(3, n_init=5, random_state=0).fit(lab)
    main = model.cluster_centers_[np.bincount(model.labels_).argmax()]
    lightness = main[0] * 100 / 255
    angle = np.degrees(np.arctan2(main[2] - 128, main[1] - 128))
    swatch = cv2.cvtColor(np.uint8([[main]]), cv2.COLOR_LAB2RGB)[0, 0]
    return {
        "depth": (
            "Light" if lightness >= 68 else "Medium" if lightness >= 50 else "Deep"
        ),
        "undertone": (
            "Warm" if angle > 62 else "Cool / rosy" if angle < 50 else "Neutral"
        ),
        "hex": "#%02x%02x%02x" % tuple(int(v) for v in swatch),
    }


def similar_products(query, top=3):
    """Finds products whose text is closest to the user's words (TF-IDF + cosine similarity)."""
    texts = [
        f"{p['name']} {p['ingredients']} {p['about']} {' '.join(p['concerns'])}"
        for p in CATALOG
    ]
    vectors = TfidfVectorizer(stop_words="english").fit(texts + [query])
    scores = cosine_similarity(vectors.transform([query]), vectors.transform(texts))[0]
    return [
        (CATALOG[i], float(scores[i]))
        for i in np.argsort(scores)[::-1][:top]
        if scores[i] > 0.05
    ]
