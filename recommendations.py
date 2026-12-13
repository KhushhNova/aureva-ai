# concern key: (ingredients, product type, when to use, caution)
GUIDE = {
    "glow": (
        ["Vitamin C", "Niacinamide", "Gentle exfoliation"],
        "Brightening serum",
        "Morning, under sunscreen",
        "Vitamin C can sting; patch-test first.",
    ),
    "tone": (
        ["Niacinamide", "Vitamin C", "Alpha arbutin"],
        "Tone-care serum",
        "Once daily",
        "Use sunscreen every morning.",
    ),
    "spots": (
        ["Niacinamide", "Azelaic acid", "Vitamin C"],
        "Tone-care serum",
        "Once daily",
        "Sunscreen every morning matters most.",
    ),
    "blemish": (
        ["Salicylic acid", "Niacinamide"],
        "Gentle BHA cleanser or serum",
        "2-3 nights a week",
        "Stop if skin stings or peels.",
    ),
    "redness": (
        ["Panthenol", "Centella asiatica", "Ceramides"],
        "Fragrance-free soothing moisturiser",
        "Morning and night",
        "Avoid scrubs.",
    ),
    "under_eye": (
        ["Caffeine", "Hyaluronic acid", "Niacinamide"],
        "Eye gel or cream",
        "Morning and night",
        "Sleep and genetics also play a role.",
    ),
    "texture": (
        ["Lactic acid", "Hyaluronic acid"],
        "Mild exfoliant",
        "1-2 nights a week",
        "Don't combine with other acids at first.",
    ),
}


def skin_routine(concerns):
    keys = [c["key"] for c in concerns]
    morning = ["Gentle cleanser", "Moisturiser", "Broad-spectrum SPF 30+"]
    night = ["Gentle cleanser", "Moisturiser"]
    actives = [
        f"{GUIDE[k][1]} ({GUIDE[k][2].lower()})"
        for k in ("redness", "blemish", "spots", "tone", "texture")
        if k in keys
    ]
    actives = list(dict.fromkeys(actives))  # no repeated steps
    if actives:
        night.insert(
            1,
            " / ".join(actives)
            + (" - use on different nights" if len(actives) > 1 else ""),
        )
    if "glow" in keys:
        morning.insert(1, "Vitamin C serum")
    if "under_eye" in keys:
        morning.insert(1, "Eye gel or cream")
        night.insert(1, "Eye gel or cream")
    return morning, night


def hair_tips(features, feel="Not sure"):
    tips = ["Choose shampoo for your scalp type.", "Condition lengths and ends."]
    if features["frizz"] > 15:
        tips.append(
            "Outline looks frizzy: try a leave-in conditioner (glycerin, argan oil, dimethicone) and a microfibre towel."
        )
    if features["volume"] < 0.5:
        tips.append(
            "Visible volume looks low (hairstyle affects this): try a lightweight volumising shampoo."
        )
    if feel == "Dry / rough":
        tips.append("Use a hydrating mask once a week and avoid very hot water.")
    if feel == "Oily at roots":
        tips.append(
            "Wash with a gentle shampoo on the scalp and keep conditioner on the lengths only."
        )
    return tips


from products import CATALOG

PRODUCTS = {}
for _p in CATALOG:
    for _c in _p["concerns"]:
        PRODUCTS.setdefault(_c, []).append((_p["name"], _p["ingredients"], _p["url"]))
