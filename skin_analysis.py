"""Experimental colour measurements. NOT a trained or medically validated model."""

import cv2
import numpy as np
from face_utils import get_landmarks

# zone: (landmark number, circle radius as a fraction of face width)
ZONES = {
    "Forehead": (151, 0.10),
    "Left cheek": (50, 0.09),
    "Right cheek": (280, 0.09),
    "Chin": (199, 0.07),
    "Left under-eye": (145, 0.04),
    "Right under-eye": (374, 0.04),
}
# under-eye zone sits a little below the lower eyelid, towards the cheek (avoids lashes)
CHEEK_OF = {145: 50, 374: 280}


def _blobs(mask, zone):
    """Count small separate patches inside a zone (ignores noise and big shadows)."""
    found = (mask & zone).astype(np.uint8)
    found = cv2.morphologyEx(found, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
    _, _, stats, _ = cv2.connectedComponentsWithStats(found)
    return sum(8 <= s[cv2.CC_STAT_AREA] <= 250 for s in stats[1:])


def analyse_skin_regions(image_rgb):
    points = get_landmarks(image_rgb)
    if points is None:
        return {}
    face_w = np.linalg.norm(points[454] - points[234])
    if face_w < 90:  # too few pixels to measure anything
        return {"too_small": True}
    scale = 400 / face_w
    img = cv2.resize(image_rgb, None, fx=scale, fy=scale)
    points = points * scale
    lab = cv2.cvtColor(img, cv2.COLOR_RGB2LAB).astype(np.float32)
    light, red = lab[..., 0], lab[..., 1]
    # Compare each pixel with its surroundings, so uneven lighting matters less
    darker = cv2.GaussianBlur(light, (0, 0), 9) - light
    redder = red - cv2.GaussianBlur(red, (0, 0), 9)
    rough = np.abs(light - cv2.GaussianBlur(light, (0, 0), 2))

    # Colour (not brightness) unevenness: face shape and lighting change brightness, not skin colour
    smooth = cv2.GaussianBlur(np.hypot(red - 128, lab[..., 2] - 128), (0, 0), 4)
    zones, masks = {}, {}
    for name, (index, radius) in ZONES.items():
        mask = np.zeros(light.shape, np.uint8)
        centre = points[index]
        if index in CHEEK_OF:
            centre = centre + 0.3 * (points[CHEEK_OF[index]] - centre)
        cv2.circle(mask, tuple(map(int, centre)), int(400 * radius), 1, -1)
        mask = mask.astype(bool)
        if mask.sum() < 100:
            continue
        masks[name] = mask
        zones[name] = {
            "brightness": round(float(np.median(light[mask])), 1),
            "redness": round(float(np.median(red[mask])), 1),
            "texture": round(float(np.median(rough[mask])), 2),
            "patchiness": round(float(np.std(smooth[mask])), 2),
            "dark_spots": _blobs((darker > 9) & (light > 70), mask),
            "red_spots": _blobs(redder > 6, mask),
        }
    if len(zones) < 4:
        return {}

    main = [z for z in zones if "under-eye" not in z]
    concerns = []

    def add(key, name, found, text):
        if found:  # one card per concern type, so no duplicates
            concerns.append(
                {
                    "key": key,
                    "name": name,
                    "zones": found,
                    "observation": f"{text} Seen in: {', '.join(found)}.",
                }
            )

    add(
        "spots",
        "Dark spot-like areas",
        [z for z in main if zones[z]["dark_spots"] >= 3],
        "Small areas darker than nearby skin (moles, facial hair or shadows can also cause this).",
    )
    add(
        "blemish",
        "Blemish-like areas",
        [z for z in main if zones[z]["red_spots"] >= 2],
        "Small areas redder than nearby skin.",
    )
    if main:
        base_red = np.median([zones[z]["redness"] for z in main])
        add(
            "redness",
            "Redness appearance",
            [z for z in main if zones[z]["redness"] - base_red >= 5],
            "Colour looks redder than the rest of the face.",
        )
    add(
        "tone",
        "Uneven-looking tone",
        [z for z in main if zones[z]["patchiness"] >= 4],
        "Patches of lighter and darker skin (shadows can also cause this).",
    )
    under = []
    for side in ("Left", "Right"):
        eye, cheek = zones.get(f"{side} under-eye"), zones.get(f"{side} cheek")
        if eye and cheek and cheek["brightness"] - eye["brightness"] >= 16:
            under.append(f"{side} under-eye")
    add(
        "under_eye",
        "Under-eye darkness appearance",
        under,
        "Looks darker than the cheek below (eye shadow or lighting can affect this).",
    )
    add(
        "texture",
        "Visible texture",
        [z for z in main if zones[z]["texture"] >= 4],
        "More fine light-and-dark variation (camera noise can affect this).",
    )
    names = {
        "spots": "Dark spot-like areas",
        "blemish": "Blemish-like areas",
        "redness": "Redness",
        "under_eye": "Under-eye darkness",
        "tone": "Uneven tone",
        "texture": "Visible texture",
    }
    noticed = {c["key"] for c in concerns}
    checked = [(label, key in noticed) for key, label in names.items()]
    return {"zones": zones, "concerns": concerns, "checked": checked}
