from pathlib import Path

import numpy as np
import pandas as pd
import streamlit as st
from PIL import Image, ImageOps

import history
from features import show_extras
from face_utils import get_landmarks
from hair_analysis import analyze_hair
from image_quality import check_image_quality
from recommendations import GUIDE, PRODUCTS, hair_tips, skin_routine
from ml import skin_tone
from report import build_pdf
from skin_analysis import analyse_skin_regions
from theme import apply_theme

st.set_page_config(page_title="AURÉVA AI", page_icon="✨", layout="wide")
apply_theme()


def slug(name):
    return (
        name.split()[0].lower()
        + "_"
        + "".join(ch for ch in name.lower() if ch.isalnum())[-12:]
    )


def show_products(key):
    for name, contains, url in PRODUCTS.get(key, []):
        picture, details = st.columns([1, 5])
        photo = next(Path(__file__).parent.glob(f"product_images/{slug(name)}.*"), None)
        if photo:
            picture.image(str(photo), width=100)
        details.markdown(f"🛍️ [{name}]({url})\n\n{contains}")
    if key in PRODUCTS:
        st.caption(
            "Start with one new product at a time. Avoid retinoids if pregnant or breastfeeding."
        )


EXTRA = {
    "Pimples / acne": "blemish",
    "Dullness / low glow": "glow",
    "Dark spots": "spots",
    "Redness": "redness",
    "Rough texture": "texture",
}


def show_skin(image, points, extra=()):
    st.header("Skin analysis")
    results = analyse_skin_regions(image)
    if results.get("too_small"):
        st.error(
            "Your face has too few pixels in this photo. Upload a larger, closer photo "
            "(face at least about 150 pixels wide)."
        )
        return None
    if not results:
        st.error(
            "No clear face found. Face the camera, move closer and use even light."
        )
        return None
    concerns = results["concerns"]
    have = {c["key"] for c in concerns}
    concerns = concerns + [
        {
            "key": EXTRA[n],
            "name": f"{n} (you told us)",
            "observation": "Self-reported. A photo cannot confirm this.",
        }
        for n in extra
        if EXTRA[n] not in have
    ]
    a, b, c = st.columns(3)
    a.metric("Observations", len(concerns))
    b.metric("Areas checked", len(results["zones"]))
    c.metric("Analysis type", "Visual")
    if not concerns:
        st.info(
            "No strong visual pattern found. This does not mean there are no skin concerns."
        )
    with st.expander("What we checked", expanded=True):
        for label, noticed in results["checked"]:
            st.write(
                ("🟡 " if noticed else "✅ ")
                + label
                + (" - noticed" if noticed else " - nothing clear")
            )
        st.caption(
            "Thresholds are rough settings, not validated on a dataset. Lighting and photo size matter."
        )
    st.session_state["last_analysis"] = (
        "; ".join(c["name"] for c in concerns) or "nothing clear noticed"
    )
    tone = skin_tone(image, points)
    if tone:
        with st.container(border=True):
            st.subheader("Skin tone (experimental)")
            st.markdown(
                f'<span style="display:inline-block;width:46px;height:46px;border-radius:50%;'
                f'background:{tone["hex"]};vertical-align:middle"></span> &nbsp; '
                f'**{tone["depth"]}** depth · **{tone["undertone"]}** undertone',
                unsafe_allow_html=True,
            )
            st.caption(
                "Found with K-Means colour clustering. Lighting changes this a lot, so use daylight."
            )
    for c in concerns:
        ingredients, product, when, caution = GUIDE[c["key"]]
        with st.container(border=True):
            st.subheader(c["name"])
            st.write(c["observation"])
            st.write(f"**Ingredients:** {', '.join(ingredients)}")
            st.write(f"**Product type:** {product} · {when}")
            st.caption(caution)
            show_products(c["key"])
    st.subheader("Your routine")
    for column, title, steps in zip(
        st.columns(2), ("Morning", "Night"), skin_routine(concerns)
    ):
        column.markdown(
            f"**{title}**\n" + "".join(f"\n{i}. {s}" for i, s in enumerate(steps, 1))
        )
    st.caption(
        "Patch-test new products. Check with a doctor if pregnant, or for painful or lasting concerns."
    )
    st.download_button(
        "📄 Download PDF report",
        build_pdf(concerns, *skin_routine(concerns), PRODUCTS, tone),
        "aureva_report.pdf",
        mime="application/pdf",
    )
    with st.expander("Zone measurements"):
        st.dataframe(pd.DataFrame(results["zones"]).T)
    return {
        "observations": len(results["concerns"]),
        "dark_spots": sum(z["dark_spots"] for z in results["zones"].values()),
        "red_spots": sum(z["red_spots"] for z in results["zones"].values()),
    }


def show_hair(image, feel="Not sure"):
    st.header("Hair analysis")
    shown, f = analyze_hair(image)
    if shown is None:
        st.warning(
            "Hair region not found. Show your full head against a plain background."
        )
        return None
    left, right = st.columns(2)
    left.image(shown, caption="Estimated hair region (check that it looks right)")
    a, b = right.columns(2)
    a.metric("Volume", f["volume"])
    b.metric("Texture edges %", f["texture"])
    right.caption(
        "Shine: "
        + ("glossy" if f["shine"] > 4 else "mostly matte")
        + f" ({f['shine']}%)"
    )
    a.metric("Frizz edges %", f["frizz"])
    b.metric("Density appearance %", f["fill"])
    st.session_state["last_hair"] = (
        f"frizz {f['frizz']}, shine {f['shine']}, volume {f['volume']}"
    )
    for tip in hair_tips(f, feel):
        right.write(f"• {tip}")
    keys = (["frizz"] if f["frizz"] > 15 else []) + (
        ["dry_hair"] if feel == "Dry / rough" else []
    )
    for key in dict.fromkeys(keys):
        show_products(key)
    st.caption(
        "Rough photo estimates. They cannot detect hair loss, damage, dryness or dandruff."
    )
    return {"hair_volume": f["volume"], "frizz": f["frizz"]}


analyse_tab, space_tab, history_tab, compare_tab = st.tabs(
    ["✨ Analyse", "🛍️ Beauty Space", "📈 Progress", "🪞 Before & After"]
)

with space_tab:
    show_extras()

with analyse_tab:
    left, right = st.columns(2)
    mode = left.radio(
        "1 · What shall we look at?",
        ["Skin Analysis", "Hair Analysis", "Both"],
        horizontal=True,
    )
    source = right.radio(
        "2 · Add your photo", ["Upload Photo", "Use Camera"], horizontal=True
    )
    if source == "Upload Photo":
        file = st.file_uploader("Choose your photo", type=["jpg", "jpeg", "png"])
    else:
        file = st.camera_input("Take a photo")
    with st.expander("Optional: tell us what a photo cannot show"):
        extra = st.multiselect("Skin concerns", list(EXTRA))
        feel = st.selectbox(
            "How does your hair feel?",
            ["Not sure", "Dry / rough", "Normal", "Oily at roots"],
        )
    if not file:
        st.info("👆 Add a photo to begin. Your results and routine will appear here.")
    if file:
        try:
            pil = ImageOps.exif_transpose(Image.open(file)).convert("RGB")
            pil.thumbnail((1600, 1600))
            image = np.array(pil)
            st.columns([1, 1, 1])[1].image(
                image, caption="Your photo", use_container_width=True
            )
            points = get_landmarks(image)
            has_face = points is not None
            if not has_face:
                st.error(
                    "📸 Please upload a **human face photo only**. Animals, objects and drawings "
                    "can't be analysed. Face the camera with your full face visible."
                )
            elif mode != "Hair Analysis" and np.ptp(points[:, 0]) < 350:
                st.warning(
                    "Your face is small in this photo, so skin details can be missed. "
                    "For skin analysis, upload a close-up where your face fills the frame."
                )
            quality = check_image_quality(image) if has_face else {"issues": []}
            for issue in quality["issues"]:
                st.warning(issue)
            if quality["issues"]:
                st.info(
                    "Please retake the photo. Results from poor photos are unreliable."
                )
            if has_face and (not quality["issues"] or st.checkbox("Analyse anyway")):
                record = {}
                with st.spinner("Analysing..."):
                    if mode != "Hair Analysis":
                        record.update(show_skin(image, points, extra) or {})
                    if mode != "Skin Analysis":
                        record.update(show_hair(image, feel) or {})
                st.caption(
                    "Experimental image measurements, not validated AI results or medical advice."
                )
                if record and st.button("Save results (numbers only, no photo)"):
                    history.save(record)
                    st.success("Saved on this computer.")
        except Exception as error:
            st.error("This photo could not be analysed.")
            st.exception(error)

with history_tab:
    records = history.load()
    if not records:
        st.info("No saved results yet.")
    else:
        table = pd.DataFrame(records).set_index("date")
        st.dataframe(table)
        if len(table) > 1:
            st.subheader("Previous vs latest")
            st.dataframe(table.tail(2).T)
            st.caption(
                "Compare only photos taken with the same light, distance and camera."
            )
        if st.button("Delete all history"):
            history.clear()
            st.rerun()

with compare_tab:
    st.caption("Photos are only shown here. The app does not save them.")
    for column, label in zip(st.columns(2), ("Before", "After")):
        photo = column.file_uploader(label, type=["jpg", "jpeg", "png"], key=label)
        if photo:
            column.image(ImageOps.exif_transpose(Image.open(photo)))
