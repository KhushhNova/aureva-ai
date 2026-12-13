"""Shop and wishlist, ingredient checker and daily routine streak."""

from datetime import date, timedelta
from pathlib import Path

import streamlit as st

from ml import similar_products
from recommendations import PRODUCTS

FOLDER = Path(__file__).parent
LABELS = {
    "under_eye": "Under-eye",
    "spots": "Dark spots",
    "tone": "Uneven tone",
    "blemish": "Blemishes",
    "redness": "Redness",
    "texture": "Texture",
    "frizz": "Hair frizz",
}
# word to look for: (what it is commonly used for, caution)
INGREDIENTS = {
    "niacinamide": ("Tone and barrier support", ""),
    "caffeine": ("Look of puffiness", ""),
    "hyaluron": ("Hydration", ""),
    "glycerin": ("Hydration", ""),
    "ceramide": ("Barrier support", ""),
    "panthenol": ("Soothing", ""),
    "centella": ("Soothing", ""),
    "salicylic": ("Pores and blemishes", "Can dry or irritate."),
    "glycolic": ("Exfoliation", "Use sunscreen."),
    "lactic": ("Gentle exfoliation", "Use sunscreen."),
    "azelaic": ("Blemishes and tone", "Can tingle."),
    "ascorb": ("Vitamin C, brightening", ""),
    "arbutin": ("Look of dark spots", ""),
    "retin": ("Retinoid, texture and lines", "Avoid in pregnancy."),
    "parfum": ("Fragrance", "May irritate sensitive skin."),
    "fragrance": ("Fragrance", "May irritate sensitive skin."),
}


def load():
    return st.session_state.setdefault("user_data", {"wishlist": [], "days": []})


def save(data):
    st.session_state["user_data"] = data


def streak(days):
    day, count = date.today(), 0
    if day.isoformat() not in days:
        day -= timedelta(days=1)
    while day.isoformat() in days:
        day, count = day - timedelta(days=1), count + 1
    return count


def slug(name):
    return (
        name.split()[0].lower()
        + "_"
        + "".join(c for c in name.lower() if c.isalnum())[-12:]
    )


def show_extras():
    data = load()
    st.header("Your beauty space")
    shop, checker, routine = st.tabs(
        ["Shop & Wishlist", "Ingredient checker", "My streak"]
    )
    with shop:
        catalog = {}
        for concern, items in PRODUCTS.items():
            for name, contains, url in items:
                item = catalog.setdefault(
                    name, {"contains": contains, "url": url, "for": []}
                )
                item["for"].append(LABELS.get(concern, concern))
        wanted = st.text_input(
            "✨ Describe what you need",
            placeholder="e.g. soothe redness, dark circles, frizzy hair",
        )
        for product, score in (similar_products(wanted) if wanted else []):
            st.success(
                f"**{product['name']}** · {product['ingredients']} · match {score:.0%}"
            )
        if wanted:
            st.caption(
                "Matches your words with product text (TF-IDF + cosine similarity, a classic ML method)."
            )
        concern = st.selectbox("Shop by concern", ["All"] + list(LABELS.values()))
        search = st.text_input("Search product or ingredient").lower()
        wished_only = st.toggle("Show my wishlist only")
        columns = st.columns(3)
        shown = 0
        for name, item in catalog.items():
            saved = name in data["wishlist"]
            if (
                (concern != "All" and concern not in item["for"])
                or (wished_only and not saved)
                or search not in f"{name} {item['contains']}".lower()
            ):
                continue
            with columns[shown % 3].container(border=True):
                photo = next(FOLDER.glob(f"product_images/{slug(name)}.*"), None)
                if photo:
                    st.image(str(photo), width=130)
                st.markdown(f"**{name}**")
                st.caption(item["contains"])
                st.markdown(f"[View product]({item['url']})")
                if st.button("♥ Saved" if saved else "♡ Wishlist", key=name):
                    (
                        data["wishlist"].remove(name)
                        if saved
                        else data["wishlist"].append(name)
                    )
                    save(data)
                    st.rerun()
            shown += 1
        if not shown:
            st.info("No products match.")
    with checker:
        text = st.text_area("Paste the ingredient list from any product pack").lower()
        if text:
            found = [(k, v) for k, v in INGREDIENTS.items() if k in text]
            for word, (use, caution) in found:
                st.write(
                    f"**{word.title()}** · {use} {'⚠️ ' + caution if caution else ''}"
                )
            if not found:
                st.info("No ingredients from our short list were found.")
            st.caption(
                "Checks a short list only. It cannot tell whether a product is safe for you."
            )
    with routine:
        st.metric("Day streak 🔥", streak(data["days"]))
        steps = ["Cleansed", "Moisturised", "Applied sunscreen"]
        done = [st.checkbox(step, key=f"{step}{date.today()}") for step in steps]
        if st.button("Complete today", disabled=not all(done)):
            data["days"] = sorted(set(data["days"]) | {date.today().isoformat()})
            save(data)
            st.rerun()
