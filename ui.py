import hashlib
import base64
from pathlib import Path
from html import escape
from io import BytesIO

import requests
import streamlit as st
from PIL import Image, ImageOps

# ==========================================
# PROJECT CONFIGURATION
# ==========================================

API_URL = "http://127.0.0.1:8000/predict"


st.set_page_config(
    page_title="ANIMA | AI Vision Studio",
    page_icon="🐾",
    layout="wide",
    initial_sidebar_state="expanded"
)


def render(markup: str) -> None:
    """Render HTML safely through st.markdown.

    Markdown turns lines indented by 4+ spaces (after a blank line) into a
    code block, so strip indentation and drop blank lines first.
    """
    clean = "\n".join(line.strip() for line in markup.splitlines() if line.strip())
    st.markdown(clean, unsafe_allow_html=True)


# ==========================================
# DESIGN SYSTEM
# ==========================================

render("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Cinzel+Decorative:wght@700&family=Cinzel:wght@500;700&family=Cormorant+Garamond:ital,wght@0,500;0,600;0,700;1,500&family=Inter:wght@300;400;500;600;700&display=swap');
:root {
    --bg: #07080b;
    --panel: #0f1116;
    --gold: #4f8cff;
    --gold-light: #c9ddff;
    --gold-dim: rgba(79,140,255,.22);
    --ivory: #f5f0e6;
    --muted: #938d81;
    --serif: 'Cormorant Garamond', Georgia, serif;
}
html, body, .stApp { font-family: 'Inter', sans-serif; }
.stApp {
    background:
        radial-gradient(ellipse 70% 45% at 50% -8%, rgba(79,140,255,.13), transparent 70%),
        radial-gradient(ellipse 40% 40% at 100% 100%, rgba(35,75,145,.10), transparent 70%),
        var(--bg);
    color: var(--ivory);
}
header[data-testid="stHeader"] { background: transparent; }
footer, #MainMenu { visibility: hidden; }
.block-container { max-width: 1240px; padding-top: 2.5rem; padding-bottom: 3rem; }

/* Sidebar */
section[data-testid="stSidebar"] { background: #0a0b0f; border-right: 1px solid var(--gold-dim); }
.brand { text-align: center; padding: 8px 0 26px; border-bottom: 1px solid var(--gold-dim); }
.brand-name { font-family: var(--serif); font-size: 38px; letter-spacing: 10px; padding-left: 10px; color: var(--gold-light); }
.brand-sub { font-size: 9px; letter-spacing: 4px; color: var(--muted); }
.side-title { font-size: 10px; letter-spacing: 3px; color: var(--gold); margin: 26px 0 8px; }
.side-row { display: flex; justify-content: space-between; gap: 10px; padding: 12px 0; border-bottom: 1px solid rgba(255,255,255,.06); font-size: 13px; color: var(--ivory); }
.side-row span:last-child { color: var(--muted); font-size: 11px; }

/* Hero */
.hero { text-align: center; padding: 34px 10px 44px; }
.eyebrow { font-size: 10px; letter-spacing: 6px; color: var(--gold); }
.hero-title { font-family: var(--serif); font-weight: 500; font-size: clamp(42px, 6vw, 78px); line-height: 1.05; margin: 18px 0; color: var(--ivory); }
.hero-title em { background: linear-gradient(100deg, #2563eb, #f6e3b4 50%, #2563eb); -webkit-background-clip: text; background-clip: text; color: transparent; }
.hero-sub { color: var(--muted); font-size: 14px; font-weight: 300; line-height: 1.9; max-width: 540px; margin: 0 auto; }
.rule { width: 70px; height: 1px; margin: 28px auto 0; background: linear-gradient(90deg, transparent, var(--gold), transparent); }

/* Stats */
.stats { display: flex; flex-wrap: wrap; border-top: 1px solid var(--gold-dim); border-bottom: 1px solid var(--gold-dim); }
.stat { flex: 1; min-width: 180px; text-align: center; padding: 22px 8px; }
.stat-value { font-family: var(--serif); font-size: 36px; color: var(--gold-light); }
.stat-label { font-size: 9px; letter-spacing: 3px; color: var(--muted); }

/* Section titles */
.section { display: flex; align-items: center; gap: 18px; margin: 46px 0 22px; }
.section b { font-family: var(--serif); font-weight: 600; font-size: 27px; color: var(--ivory); white-space: nowrap; }
.section i { flex: 1; height: 1px; background: linear-gradient(90deg, var(--gold-dim), transparent); }
.section small { font-size: 10px; letter-spacing: 3px; color: var(--gold); }

/* Real Streamlit containers used as panels */
.st-key-control_panel, .st-key-preview_panel {
    background: linear-gradient(160deg, #13151b, #0c0d11);
    border: 1px solid var(--gold-dim);
    border-radius: 6px;
    padding: 26px;
    box-shadow: 0 30px 60px rgba(0,0,0,.40);
}
.st-key-preview_panel { min-height: 420px; justify-content: center; }
.st-key-preview_panel img { max-height: 420px; object-fit: contain; }
.empty { text-align: center; }
.empty-mark { font-family: var(--serif); font-size: 60px; color: var(--gold); opacity: .55; }
.empty-title { font-family: var(--serif); font-size: 25px; color: var(--ivory); }
.empty-sub { font-size: 12px; color: var(--muted); margin-top: 6px; }

/* Widgets */
[data-testid="stFileUploaderDropzone"] { background: rgba(79,140,255,.04); border: 1px dashed rgba(79,140,255,.45); border-radius: 4px; }
[data-testid="stWidgetLabel"] p { font-size: 11px; letter-spacing: 2px; text-transform: uppercase; color: var(--gold); }
.stButton > button {
    min-height: 52px;
    border: 0;
    border-radius: 3px;
    background: linear-gradient(100deg, #2563eb, #c9ddff 50%, #2563eb);
    background-size: 200% 100%;
    color: #15100a;
    transition: background-position .5s ease, box-shadow .3s ease;
}
.stButton > button p { font-weight: 700; font-size: 12px; letter-spacing: 4px; }
.stButton > button:hover, .stButton > button:focus:not(:active) { color: #15100a; background-position: 100% 0; box-shadow: 0 10px 34px rgba(79,140,255,.28); }

/* Result cards */
.cards { display: flex; flex-wrap: wrap; gap: 24px; justify-content: center; }
.card {
    flex: 1; min-width: 280px; max-width: 600px; text-align: center; padding: 34px 30px;
    background: linear-gradient(170deg, #15171e, #0b0c10);
    border: 1px solid var(--gold-dim); border-radius: 6px;
    animation: rise .6s ease both;
}
.card.best { border-color: var(--gold); box-shadow: 0 0 45px rgba(79,140,255,.12); }
.card-model { font-size: 10px; letter-spacing: 5px; color: var(--gold); }
.card-icon { font-size: 54px; margin: 20px 0 4px; }
.card-animal { font-family: var(--serif); font-size: 46px; font-weight: 600; color: var(--ivory); }
.card-score { font-family: var(--serif); font-size: 32px; color: var(--gold-light); margin-top: 18px; }
.card-label { font-size: 9px; letter-spacing: 3px; color: var(--muted); }
.bar { height: 3px; margin-top: 18px; background: rgba(255,255,255,.08); }
.bar div { height: 100%; background: linear-gradient(90deg, #1d4ed8, #c9ddff); }
@keyframes rise { from { opacity: 0; transform: translateY(14px); } to { opacity: 1; transform: none; } }

/* Verdict and footer */
.verdict { margin-top: 24px; padding: 22px; text-align: center; border-top: 1px solid var(--gold-dim); border-bottom: 1px solid var(--gold-dim); }
.verdict-title { font-family: var(--serif); font-size: 27px; color: var(--gold-light); }
.verdict-sub { font-size: 12px; color: var(--muted); margin-top: 6px; }
.foot { text-align: center; margin-top: 70px; padding-top: 28px; border-top: 1px solid var(--gold-dim); }
.foot-name { font-family: var(--serif); font-size: 24px; letter-spacing: 9px; color: var(--gold); }
.foot-sub { font-size: 9px; letter-spacing: 3px; color: var(--muted); margin-top: 8px; }

/* ===== Grand layer ===== */
.stApp::before {
    content: ""; position: fixed; inset: 0; pointer-events: none;
    background-image:
        radial-gradient(1.5px 1.5px at 20px 30px, rgba(201,221,255,.75), transparent),
        radial-gradient(1px 1px at 140px 90px, rgba(201,221,255,.5), transparent),
        radial-gradient(1px 1px at 90px 190px, rgba(201,221,255,.4), transparent);
    background-size: 230px 260px;
    opacity: .35;
    animation: dust 40s linear infinite;
}
@keyframes dust { to { background-position: 0 -520px; } }

/* Hero */
.hero {
    position: relative; overflow: hidden; padding: 84px 24px 88px; margin-bottom: 30px;
    border: 1px solid var(--gold);
    outline: 1px solid var(--gold-dim); outline-offset: 7px;
    background:
        repeating-conic-gradient(from 0deg at 50% 118%, rgba(79,140,255,.075) 0deg 3deg, transparent 3deg 9deg),
        radial-gradient(ellipse at 50% 100%, rgba(79,140,255,.22), transparent 65%),
        linear-gradient(180deg, #0b0c11, #14110c);
}
.halo {
    position: absolute; left: 50%; top: 50%; width: 500px; height: 500px; margin: -250px 0 0 -250px;
    border-radius: 50%; border: 1px solid var(--gold-dim);
    animation: spin 90s linear infinite;
}
.halo::before, .halo::after { content: ""; position: absolute; border-radius: 50%; }
.halo::before { inset: 22px; border: 1px dashed rgba(79,140,255,.28); }
.halo::after { inset: 52px; border: 1px solid rgba(79,140,255,.10); }
@keyframes spin { to { transform: rotate(360deg); } }
.hero > :not(.halo):not(.corner) { position: relative; }
.hero-title { font-family: 'Cinzel Decorative', 'Cinzel', var(--serif); font-weight: 700; font-size: clamp(38px, 5.6vw, 72px); }
.hero-title em {
    display: block; font-family: var(--serif); font-weight: 500; font-size: 1.15em;
    background: linear-gradient(100deg, #1d4ed8 10%, #fff3d0 45%, #2563eb 80%);
    background-size: 220% 100%;
    -webkit-background-clip: text; background-clip: text;
    animation: shine 6s ease-in-out infinite alternate;
}
@keyframes shine { from { background-position: 0 0; } to { background-position: 100% 0; } }
.corner { position: absolute; width: 44px; height: 44px; border: 2px solid var(--gold); }
.tl { top: 14px; left: 14px; border-right: 0; border-bottom: 0; }
.tr { top: 14px; right: 14px; border-left: 0; border-bottom: 0; }
.bl { bottom: 14px; left: 14px; border-right: 0; border-top: 0; }
.br { bottom: 14px; right: 14px; border-left: 0; border-top: 0; }
.ornament { color: var(--gold); letter-spacing: 14px; font-size: 12px; margin-top: 26px; }

/* Headings and panels */
.section { justify-content: center; }
.section b { font-family: 'Cinzel', var(--serif); letter-spacing: 4px; text-transform: uppercase; font-size: 21px; color: var(--gold-light); }
.section i:first-child { background: linear-gradient(270deg, var(--gold), transparent); }
.section i { background: linear-gradient(90deg, var(--gold), transparent); }
.section small { display: none; }
.brand-name, .foot-name, .stat-value { font-family: 'Cinzel', var(--serif); }
.st-key-control_panel, .st-key-preview_panel {
    border: 1px solid var(--gold); border-radius: 2px;
    outline: 1px solid var(--gold-dim); outline-offset: 6px;
}
.st-key-preview_panel img {
    border: 10px solid #f1e9d8; border-radius: 0 !important;
    box-shadow: 0 0 0 3px #3b82f6, 0 24px 50px rgba(0,0,0,.6);
}
.stButton > button { animation: glow 3s ease-in-out infinite; }
.stButton > button p { font-family: 'Cinzel', serif; }
@keyframes glow { 50% { box-shadow: 0 0 30px rgba(201,221,255,.38); } }

/* Result medallions */
.cards { gap: 34px; }
.card { position: relative; border: 1px solid var(--gold-dim); border-radius: 220px 220px 4px 4px; padding: 52px 28px 40px; }
.card.best { border: 2px solid var(--gold); box-shadow: 0 0 70px rgba(79,140,255,.22); }
.ribbon { font-family: 'Cinzel', serif; font-size: 10px; letter-spacing: 4px; color: #15100a; background: linear-gradient(100deg, #2563eb, #c9ddff, #2563eb); display: inline-block; padding: 5px 18px; margin-bottom: 14px; }
.ring {
    width: 184px; height: 184px; margin: 22px auto; border-radius: 50%; padding: 7px;
    background: conic-gradient(from 0deg, #1d4ed8, #fff3d0 calc(var(--p) * 1%), rgba(255,255,255,.08) 0);
    box-shadow: 0 0 34px rgba(79,140,255,.18);
}
.ring div { width: 100%; height: 100%; border-radius: 50%; background: radial-gradient(circle, #101a2e, #0b0c10); display: flex; align-items: center; justify-content: center; font-size: 82px; }
.card-animal { font-family: 'Cinzel', var(--serif); letter-spacing: 5px; text-transform: uppercase; font-size: 36px; }
.card-score { font-size: 42px; }

.hero-sub { color: #c4bdae; }
@media (prefers-reduced-motion: reduce) { * { animation: none !important; } }
</style>
""")

# ==========================================
# HERO BACKGROUND IMAGE
# Put herd_background.png in the same folder as this ui.py file.
# ==========================================
BACKGROUND_IMAGE_PATH = Path(__file__).parent / "herd_background.png"  # <-- غيّر المسار أو اسم الصورة هنا لو حابب
if BACKGROUND_IMAGE_PATH.exists():
    image_base64 = base64.b64encode(BACKGROUND_IMAGE_PATH.read_bytes()).decode("utf-8")
    st.markdown(
        f"""<style>
        .hero {{
            background-image:
                linear-gradient(rgba(5, 8, 16, .48), rgba(5, 8, 16, .62)),
                url("data:image/png;base64,{image_base64}") !important;
            background-size: cover !important;
            background-position: center !important;
        }}
        </style>""",
        unsafe_allow_html=True,
    )
else:
    st.warning("Background image not found: place herd_background.png beside ui.py")


def section(number: str, title: str) -> None:
    render(f'<div class="section"><i></i><small>{number}</small><b>◆ {title} ◆</b><i></i></div>')


# ==========================================
# SIDEBAR
# ==========================================

with st.sidebar:
    render("""
    <div class="brand">
        <div class="brand-name">ANIMA</div>
        <div class="brand-sub">AI VISION STUDIO</div>
    </div>

    <div class="side-title">ENGINES</div>
    <div class="side-row"><span>CNN</span><span>Custom network</span></div>
    <div class="side-row"><span>VGG16</span><span>Transfer learning</span></div>

    <div class="side-title">COLLECTION</div>
    <div class="side-row"><span>Chicken</span><span>🐔</span></div>
    <div class="side-row"><span>Dog</span><span>🐶</span></div>
    <div class="side-row"><span>Horse</span><span>🐴</span></div>
    """)


# ==========================================
# HERO + STATS
# ==========================================

render("""
<div class="hero">
    <div class="halo"></div>
    <div class="corner tl"></div><div class="corner tr"></div>
    <div class="corner bl"></div><div class="corner br"></div>
    <div class="eyebrow">THE ART OF RECOGNITION</div>
    <div class="hero-title">See Beyond <em>the Image</em></div>
    <div class="hero-sub">
        A refined animal recognition studio powered by PyTorch, CNN and VGG16.
        Upload a photograph and let the intelligence engines reveal their verdict.
    </div>
    <div class="ornament">◇◆◇</div>
</div>
<div class="stats">
    <div class="stat"><div class="stat-value">II</div><div class="stat-label">AI MODELS</div></div>
    <div class="stat"><div class="stat-value">III</div><div class="stat-label">ANIMAL CLASSES</div></div>
    <div class="stat"><div class="stat-value">224²</div><div class="stat-label">INPUT RESOLUTION</div></div>
</div>
""")


# ==========================================
# IMAGE WORKSPACE
# ==========================================

section("01", "Image Workspace")

upload_col, preview_col = st.columns([1, 1.1], gap="large")
image = None
image_id = None

with upload_col:
    with st.container(key="control_panel"):
        uploaded_file = st.file_uploader(
            "Your photograph",
            type=["jpg", "jpeg", "png", "webp"]
        )

        model_choice = st.radio(
            "AI engine",
            ["Compare Both Models", "CNN Only", "VGG16 Only"]
        )

        analyze_button = st.button("BEGIN ANALYSIS", width="stretch")

with preview_col:
    with st.container(key="preview_panel"):
        if uploaded_file is not None:
            data = uploaded_file.getvalue()
            image_id = hashlib.md5(data).hexdigest()

            try:
                # exif_transpose keeps phone photos upright
                image = ImageOps.exif_transpose(Image.open(BytesIO(data))).convert("RGB")
            except OSError:
                st.error("This file could not be read as an image.")
            else:
                st.image(image, width="stretch")
                st.caption(f"{image.width} × {image.height} px")
        else:
            render("""
            <div class="empty">
                <div class="empty-mark">◇</div>
                <div class="empty-title">Awaiting your photograph</div>
                <div class="empty-sub">The preview will appear here.</div>
            </div>
            """)


# ==========================================
# PREDICTION
# ==========================================

current_key = (image_id, model_choice)

if analyze_button:
    if image is None:
        st.warning("Please upload an image before starting analysis.")
    else:
        models_to_run = {
            "Compare Both Models": ["cnn", "vgg16"],
            "CNN Only": ["cnn"],
            "VGG16 Only": ["vgg16"],
        }[model_choice]

        results = {}
        try:
            image_bytes = uploaded_file.getvalue()

            with st.spinner("Studying your image..."):
                for model_name in models_to_run:
                    response = requests.post(
                        API_URL,
                        files={
                            "file": (
                                uploaded_file.name,
                                image_bytes,
                                uploaded_file.type or "image/jpeg"
                            )
                        },
                        data={"model_name": model_name},
                        timeout=90
                    )

                    if not response.ok:
                        try:
                            detail = response.json().get("detail", "Prediction failed.")
                        except ValueError:
                            detail = "The prediction server returned an invalid response."
                        raise RuntimeError(detail)

                    prediction = response.json()
                    results[model_name] = (
                        prediction["class"],
                        float(prediction["confidence"]) * 100
                    )

            st.session_state["report"] = (current_key, results)

        except requests.ConnectionError:
            st.session_state.pop("report", None)
            st.error("FastAPI is not running. Start the backend before analyzing an image.")
        except requests.Timeout:
            st.session_state.pop("report", None)
            st.error("The prediction request timed out. Please try again.")
        except requests.RequestException as error:
            st.session_state.pop("report", None)
            st.error(f"Could not connect to the prediction service: {error}")
        except (KeyError, ValueError, RuntimeError) as error:
            st.session_state.pop("report", None)
            st.error(f"Prediction failed: {error}")


# ==========================================
# RESULTS
# ==========================================

report = st.session_state.get("report")

# Show only results that belong to the current image and engine choice
if report and report[0] == current_key and image is not None:
    results = report[1]
    icons = {"chicken": "🐔", "dog": "🐶", "horse": "🐴"}
    names = {"cnn": "CNN", "vgg16": "VGG16"}
    top_score = max(score for _, score in results.values())

    section("02", "The Verdict")

    cards = ""
    for model_name, (animal, confidence) in results.items():
        best = " best" if len(results) > 1 and confidence == top_score else ""
        width = max(0.0, min(100.0, confidence))
        ribbon = '<div class="ribbon">HIGHEST CONFIDENCE</div>' if best else '<div class="ribbon" style="visibility:hidden">&nbsp;</div>'
        cards += f"""
        <div class="card{best}">
            {ribbon}
            <div class="card-model">{names[model_name]} ENGINE</div>
            <div class="ring" style="--p:{width:.2f}"><div>{icons.get(animal.lower(), "🐾")}</div></div>
            <div class="card-animal">{escape(animal.title())}</div>
            <div class="card-score">{confidence:.2f}%</div>
            <div class="card-label">CONFIDENCE</div>
        </div>
        """

    render(f'<div class="cards">{cards}</div>')

    if len(results) == 2:
        (cnn_animal, cnn_score), (vgg_animal, vgg_score) = results["cnn"], results["vgg16"]
        gap = abs(vgg_score - cnn_score)

        if cnn_animal == vgg_animal:
            title = f"Both engines agree: {escape(cnn_animal.title())}"
        else:
            title = "The engines disagree"

        leader = "VGG16" if vgg_score >= cnn_score else "CNN"
        render(f"""
        <div class="verdict">
            <div class="verdict-title">{title}</div>
            <div class="verdict-sub">{leader} is more confident by {gap:.2f} points.
            Confidence is the predicted-class probability, not test accuracy.</div>
        </div>
        """)


# ==========================================
# FOOTER
# ==========================================

render("""
<div class="foot">
    <div class="foot-name">ANIMA</div>
    <div class="foot-sub">CNN · VGG16 · PYTORCH · STREAMLIT</div>
</div>
""")