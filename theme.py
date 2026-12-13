import streamlit as st

CSS = """<style>
@import url('https://fonts.googleapis.com/css2?family=Cormorant+Garamond:wght@600;700&family=DM+Sans:wght@400;500;700&display=swap');
.stApp{background:radial-gradient(circle at 10% 0%,#4d2a57 0,transparent 42%),radial-gradient(circle at 95% 25%,#33203f 0,transparent 35%),#150f1c;font-family:'DM Sans',sans-serif}
header[data-testid="stHeader"]{background:transparent}
.block-container{max-width:1050px;padding-top:2rem}
h1,h2,h3{font-family:'Cormorant Garamond',serif!important;color:#ecd3a8!important}
.hero{text-align:center;padding:2.6rem 1rem;margin-bottom:1.2rem;border:1px solid #6d5270;border-radius:28px;background:linear-gradient(135deg,#3a2444,#1f1529);box-shadow:0 18px 50px #0007}
.hero small{letter-spacing:5px;color:#d9bd8f}
.hero h1{font-size:3.8rem;margin:0;padding:.3rem 0}
.hero p{color:#cdbfd2;margin:0}
.steps{display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:14px;margin-bottom:1.4rem}
.step{background:#251a30;border:1px solid #4d3a58;border-radius:18px;padding:16px;color:#cdbfd2}
.step b{display:block;color:#ecd3a8;margin-bottom:4px}
div[data-testid="stVerticalBlockBorderWrapper"]{border-radius:20px}
div[data-testid="stMetric"]{background:linear-gradient(145deg,#33243f,#231930);border:1px solid #5b4466;border-radius:18px;padding:16px}
div[data-testid="stMetricValue"]{color:#ecd3a8;font-family:'Cormorant Garamond',serif}
.stButton>button,.stDownloadButton>button{background:linear-gradient(90deg,#d9b77e,#f1dcb4);color:#21142a;border:0;border-radius:30px;font-weight:700;padding:.5rem 1.6rem}
section[data-testid="stFileUploaderDropzone"],div[data-testid="stCameraInput"]{border:1px dashed #a88c68;border-radius:18px}
button[data-baseweb="tab"]{font-size:1rem;padding:0 18px}
div[data-testid="stImage"] img{border-radius:16px}
div[data-baseweb="tab-list"]{justify-content:center;gap:8px;background:#221830;border-radius:40px;padding:6px}
button[data-baseweb="tab"]{border-radius:30px}
button[data-baseweb="tab"][aria-selected="true"]{background:#ecd3a8}
button[data-baseweb="tab"][aria-selected="true"] p{color:#21142a;font-weight:700}
div[data-baseweb="tab-highlight"],div[data-baseweb="tab-border"]{display:none}
div[role="radiogroup"] label{background:#251a30;border:1px solid #4d3a58;border-radius:30px;padding:6px 14px}
div[role="radiogroup"] label:has(input:checked){border-color:#ecd3a8;background:#3a2748}
@media(max-width:640px){.hero h1{font-size:2.6rem}}
</style>"""

HERO = """<div class="hero"><small>BEAUTY INTELLIGENCE</small><h1>AURÉVA AI</h1>
<p>Thoughtful skin and hair insights from your photograph</p></div>
<div class="steps">
<div class="step"><b>1 · Prepare</b>Face a window. Remove glasses and filters.</div>
<div class="step"><b>2 · Capture</b>Close-up for skin. Head and hair for hair.</div>
<div class="step"><b>3 · Discover</b>See observations, ingredients and your routine.</div>
</div>"""


def apply_theme():
    st.markdown(CSS + HERO, unsafe_allow_html=True)
