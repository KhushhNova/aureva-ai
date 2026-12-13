# AURÉVA AI

Cosmetic skin and hair photo analysis prototype built with Streamlit.

**Important:** this is an experimental cosmetic tool. It is not a medical device and does not diagnose skin or hair conditions.

## How it works
- **Pretrained ML (MediaPipe):** face landmarks and person segmentation for the hair region.
- **Image processing (OpenCV):** visible cosmetic observations such as dark spot-like areas, redness, under-eye darkness and tone patchiness.
- **Classic ML (scikit-learn):** K-Means skin tone and undertone; TF-IDF product matching.
- **Recommendations:** rule-based, linked to ingredients and real product listings.
- **Extras:** PDF report, progress tracking, before/after view, ingredient checker, routine streak.

## Privacy
Photos are processed in memory and are not saved. Progress data stays in the browser session only.

## Run locally (Windows)
```
py -3.12 -m venv venv
venv\Scripts\python -m pip install -r requirements.txt
venv\Scripts\python -m streamlit run app.py
```

## Limits
No model was trained on a skin dataset. Results depend on lighting and photo quality.