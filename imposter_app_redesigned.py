from pathlib import Path

import joblib
import pandas as pd
import streamlit as st

HERE = Path(__file__).parent

st.set_page_config(
    page_title="MindScope | Impostor Phenomenon Predictor",
    page_icon="🧠",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Animated background and glassmorphism styling.
st.markdown(r"""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Space+Grotesk:wght@500;600;700&display=swap');

:root {
    --ink: #f5f1ff;
    --muted: #b9b2d5;
    --purple: #9b5cff;
    --pink: #f05abf;
    --cyan: #4edbd1;
}

.stApp {
    background:
      radial-gradient(ellipse at 15% 15%, rgba(106, 55, 190, .25), transparent 34%),
      radial-gradient(ellipse at 85% 22%, rgba(30, 105, 180, .18), transparent 32%),
      radial-gradient(ellipse at 55% 90%, rgba(173, 46, 154, .16), transparent 38%),
      #070719;
    color: var(--ink);
    font-family: 'DM Sans', sans-serif;
}

/* Slow-moving colour haze */
.stApp::before {
    content: '';
    position: fixed;
    inset: -35%;
    z-index: 0;
    pointer-events: none;
    background: conic-gradient(from 0deg at 50% 50%,
      transparent 0deg, rgba(117, 66, 255, .10) 65deg,
      transparent 130deg, rgba(38, 205, 210, .07) 205deg,
      transparent 270deg, rgba(238, 72, 190, .08) 330deg, transparent 360deg);
    filter: blur(55px);
    animation: hazeRotate 38s linear infinite;
}

/* Subtle animated star field */
.stApp::after {
    content: '';
    position: fixed;
    inset: 0;
    z-index: 0;
    pointer-events: none;
    opacity: .48;
    background-image:
      radial-gradient(2px 2px at 12% 22%, #d8a5ff 99%, transparent),
      radial-gradient(2px 2px at 78% 16%, #75e9ff 99%, transparent),
      radial-gradient(1.5px 1.5px at 66% 72%, #ff8de0 99%, transparent),
      radial-gradient(2px 2px at 28% 82%, #bca0ff 99%, transparent),
      radial-gradient(1.5px 1.5px at 91% 58%, #72e8df 99%, transparent),
      radial-gradient(1px 1px at 47% 36%, #ffffff 99%, transparent);
    background-size: 440px 390px;
    animation: starDrift 45s linear infinite;
}

@keyframes hazeRotate { to { transform: rotate(360deg); } }
@keyframes starDrift { from { transform: translateY(0); } to { transform: translateY(-90px); } }
@keyframes floatOrb { 0%,100% { transform: translate3d(0,0,0); } 50% { transform: translate3d(12px,-22px,0); } }
@keyframes pulseGlow { 0%,100% { box-shadow: 0 0 18px rgba(155,92,255,.20); } 50% { box-shadow: 0 0 34px rgba(240,90,191,.34); } }
@keyframes gradientShift { 0%,100% { background-position: 0% 50%; } 50% { background-position: 100% 50%; } }

/* Keep Streamlit content above decorative background */
[data-testid="stAppViewContainer"], [data-testid="stHeader"],
[data-testid="stSidebar"], .main, .block-container { position: relative; z-index: 1; }
[data-testid="stHeader"] { background: transparent; }
.block-container { max-width: 1440px; padding-top: 1.5rem; padding-bottom: 3rem; }

h1, h2, h3, h4, p, label, span, div { font-family: 'DM Sans', sans-serif; }
h1, h2, h3 { color: var(--ink) !important; font-family: 'Space Grotesk', sans-serif !important; }
p, label, .stMarkdown, [data-testid="stCaptionContainer"] { color: var(--muted); }

/* Sidebar */
[data-testid="stSidebar"] {
    background: linear-gradient(180deg, rgba(17,13,48,.96), rgba(8,10,31,.94));
    border-right: 1px solid rgba(173,139,255,.22);
}
[data-testid="stSidebar"] * { color: var(--ink); }

/* Hero */
.hero {
    position: relative;
    overflow: hidden;
    padding: 2rem 2.2rem;
    margin: .2rem 0 1.5rem;
    border-radius: 26px;
    border: 1px solid rgba(181,139,255,.34);
    background: linear-gradient(115deg, rgba(65,34,125,.82), rgba(22,35,91,.76), rgba(95,31,111,.72));
    background-size: 220% 220%;
    animation: gradientShift 14s ease infinite, pulseGlow 7s ease-in-out infinite;
    backdrop-filter: blur(18px);
}
.hero:after {
    content: '✧';
    position: absolute;
    right: 7%; top: -45px;
    font-size: 190px;
    color: rgba(218,195,255,.12);
    text-shadow: 0 0 35px rgba(179,119,255,.35);
    animation: floatOrb 7s ease-in-out infinite;
}
.hero h1 { font-size: clamp(2rem, 3vw, 3rem); margin: 0; letter-spacing: -.04em; }
.hero p { margin: .55rem 0 0; color: #e0d8ff; font-size: 1.02rem; }
.hero-kicker { color: #d7baff; font-size: .78rem; letter-spacing: .16em; text-transform: uppercase; font-weight: 700; margin-bottom: .55rem; }

/* Glass cards */
[data-testid="stVerticalBlockBorderWrapper"] {
    background: linear-gradient(145deg, rgba(27,23,66,.82), rgba(13,17,48,.78));
    border: 1px solid rgba(165,139,255,.25) !important;
    border-radius: 22px !important;
    box-shadow: 0 16px 45px rgba(0,0,0,.20), inset 0 1px rgba(255,255,255,.04);
    backdrop-filter: blur(18px);
}
.panel-title { font-family: 'Space Grotesk', sans-serif; font-size: 1.25rem; font-weight: 700; color: #fff; margin-bottom: .15rem; }
.panel-subtitle { color: #bdb5dc; font-size: .9rem; margin-bottom: 1.1rem; }

/* Sliders */
[data-testid="stSlider"] [data-baseweb="slider"] div[role="slider"] {
    background: #f5d7ff !important;
    border: 3px solid #a76aff !important;
    box-shadow: 0 0 15px rgba(170,99,255,.75);
}
[data-testid="stSlider"] [data-testid="stTickBar"] { background: rgba(255,255,255,.12); }
[data-testid="stSlider"] [data-baseweb="slider"] > div > div { background: linear-gradient(90deg,#8b5cf6,#e65bc5) !important; }

/* Buttons */
.stButton > button, .stDownloadButton > button {
    border: 1px solid rgba(187,143,255,.48) !important;
    border-radius: 13px !important;
    color: #fff !important;
    background: rgba(94,65,164,.28) !important;
    transition: all .25s ease !important;
    font-weight: 700 !important;
}
.stButton > button:hover, .stDownloadButton > button:hover {
    border-color: #e5a8ff !important;
    box-shadow: 0 0 22px rgba(168,92,255,.42) !important;
    transform: translateY(-2px);
}
div[data-testid="stButton"]:has(button[kind="primary"]) button {
    background: linear-gradient(100deg,#7545e8,#bd42c5,#ed579e) !important;
    background-size: 200% 200% !important;
    animation: gradientShift 5s ease infinite;
}

/* Result card */
.result {
    border-radius: 22px;
    padding: 1.6rem 1.4rem;
    text-align: left;
    color: white;
    border: 1px solid rgba(255,255,255,.20);
    box-shadow: 0 12px 35px rgba(0,0,0,.24);
    backdrop-filter: blur(18px);
    animation: resultAppear .55s ease-out;
}
@keyframes resultAppear { from { opacity: 0; transform: translateY(12px) scale(.985); } to { opacity: 1; transform: translateY(0) scale(1); } }
.result .label { font-size: .9rem; color: rgba(255,255,255,.78); }
.result .value { font-family: 'Space Grotesk', sans-serif; font-size: 2.8rem; font-weight: 700; line-height: 1.25; }
.result .score { font-size: 2rem; font-weight: 700; color: #fff; }
.result .result-note { color: rgba(255,255,255,.78); font-size: .85rem; margin-top: .35rem; }

/* Metrics and tabs */
[data-testid="stMetric"] {
    background: rgba(31,26,75,.72);
    border: 1px solid rgba(165,139,255,.22);
    border-radius: 16px;
    padding: 12px 14px;
}
[data-testid="stMetricLabel"] { color: #c8bee8 !important; }
[data-testid="stMetricValue"] { color: #fff !important; }
button[data-baseweb="tab"] { color: #cfc4ee !important; }
button[data-baseweb="tab"][aria-selected="true"] { color: #f2c8ff !important; }

/* Alerts */
[data-testid="stAlert"] { border-radius: 14px; background: rgba(42,35,88,.75); }
hr { border-color: rgba(170,145,230,.2) !important; }

/* Mobile spacing */
@media (max-width: 800px) {
  .block-container { padding: 1rem .8rem 2rem; }
  .hero { padding: 1.5rem; }
  .hero:after { right: -20px; font-size: 120px; }
}
</style>

<div aria-hidden="true" style="position:fixed;inset:0;pointer-events:none;z-index:0;overflow:hidden">
  <div style="position:absolute;width:220px;height:220px;right:7%;top:18%;border-radius:50%;background:radial-gradient(circle,rgba(147,77,255,.15),transparent 68%);filter:blur(8px);animation:floatOrb 9s ease-in-out infinite"></div>
  <div style="position:absolute;width:170px;height:170px;left:17%;bottom:5%;border-radius:50%;background:radial-gradient(circle,rgba(55,213,220,.12),transparent 70%);filter:blur(8px);animation:floatOrb 11s ease-in-out infinite reverse"></div>
</div>
""", unsafe_allow_html=True)


@st.cache_resource
def load_artifacts():
    model = joblib.load(HERE / "impostor_model.pkl")
    features = joblib.load(HERE / "impostor_features.pkl")
    return model, features


model, features = load_artifacts()

# name: (label, minimum, maximum, starting value, help text)
INPUTS = {
    "perfectionism": ("✨ Perfectionism", 16, 80, 43, "BTPS total score"),
    "self_efficacy": ("💪 Self-efficacy", 8, 40, 29, "NGSE sum score"),
    "happiness": ("😊 Happiness", 8, 48, 26, "OHS sum score"),
    "social_identity": ("🤝 Social identity", 5, 25, 19, "Social identity sum score"),
    "competition": ("🏆 Academic competition", 2, 10, 6, "Competition sum score"),
}
EXAMPLES = {
    "Example A": (60, 20, 18, 15, 6),
    "Example B": (28, 35, 34, 20, 6),
    "Reset": tuple(v[3] for v in INPUTS.values()),
}

AVERAGES = {
    "perfectionism": 43.4,
    "self_efficacy": 28.8,
    "happiness": 26.1,
    "social_identity": 18.8,
    "competition": 6.5,
}

for name, spec in INPUTS.items():
    st.session_state.setdefault(name, spec[3])


def load_example(values):
    for name, value in zip(INPUTS, values):
        st.session_state[name] = value


# Sidebar identity and navigation
with st.sidebar:
    st.markdown("""
    <div style="padding:.5rem 0 1.2rem">
      <div style="font-family:'Space Grotesk';font-size:1.65rem;font-weight:700;color:#f4eaff">✧ MindScope</div>
      <div style="color:#b9addb;font-size:.85rem">Psychological Insights</div>
    </div>
    """, unsafe_allow_html=True)
    page = st.radio("Navigation", ["Assessment", "About the project"], label_visibility="collapsed")
    st.markdown("""
    <div style="margin-top:2rem;padding:1rem;border:1px solid rgba(170,135,255,.28);border-radius:16px;background:rgba(43,30,89,.42)">
      <div style="font-weight:700;color:#d9baff;margin-bottom:.4rem">🛡 Research disclaimer</div>
      <div style="font-size:.84rem;line-height:1.55;color:#c9c0e2">This tool is for research and educational purposes only. It is not a psychological diagnosis.</div>
    </div>
    <div style="position:fixed;bottom:22px;color:#a99dc9;font-size:.8rem">✦ Research demo · 261 participants</div>
    """, unsafe_allow_html=True)

st.markdown("""
<div class="hero">
  <div class="hero-kicker">MindScope · Machine Learning Research</div>
  <h1>Impostor Phenomenon Predictor</h1>
  <p>Explore how five psychological scale scores relate to lower or higher impostor phenomenon categories.</p>
</div>
""", unsafe_allow_html=True)

if page == "Assessment":
    left, right = st.columns([1.02, 1], gap="large")

    with left:
        st.markdown('<div class="panel-title">✦ Assessment inputs</div>', unsafe_allow_html=True)
        st.markdown('<div class="panel-subtitle">Enter the total score for each psychological scale.</div>', unsafe_allow_html=True)
        example_cols = st.columns(3)
        for col, (title, example_values) in zip(example_cols, EXAMPLES.items()):
            button_label = "↺ Reset" if title == "Reset" else title
            col.button(button_label, on_click=load_example, args=(example_values,), use_container_width=True)

        with st.container(border=True):
            values = {}
            for name, (label, low, high, _, help_text) in INPUTS.items():
                values[name] = st.slider(
                    label, low, high, key=name, help=help_text,
                    label_visibility="visible"
                )

    row = pd.DataFrame([values])[features]
    prob = float(model.predict_proba(row)[0, 1])
    higher = prob >= 0.5
    category = "Higher" if higher else "Lower"
    result_colour = (
        "linear-gradient(135deg,rgba(161,54,151,.95),rgba(91,47,160,.95))"
        if higher else
        "linear-gradient(135deg,rgba(17,145,135,.95),rgba(42,89,166,.95))"
    )
    result_icon = "✦" if higher else "✓"

    with right:
        st.markdown('<div class="panel-title">✧ Prediction result</div>', unsafe_allow_html=True)
        st.markdown(f"""
        <div class="result" style="background:{result_colour}">
          <div style="display:flex;align-items:center;justify-content:space-between;gap:1rem;flex-wrap:wrap">
            <div>
              <div class="label">Predicted category</div>
              <div class="value">{result_icon} {category}</div>
              <div class="result-note">Impostor phenomenon level</div>
            </div>
            <div style="min-width:125px;border-left:1px solid rgba(255,255,255,.25);padding-left:1.3rem">
              <div class="label">Model score · Higher</div>
              <div class="score">{prob:.2f}</div>
              <div class="result-note">Model output from 0 to 1</div>
            </div>
          </div>
        </div>
        """, unsafe_allow_html=True)
        st.write("")
        st.markdown("**Lower IP**　　　　　　　　　　　　　　　 **Higher IP**")
        st.progress(prob)
        st.caption("The score is the model's output for the Higher category. It should not be interpreted as a calibrated probability.")

        if higher:
            st.info("If these results reflect concerns you are experiencing, consider speaking with a trusted mentor or university counsellor.")
        else:
            st.success("The model places this set of scores in the Lower category.")
        st.warning("Research demonstration only. This prediction is not a psychological diagnosis.")

    st.markdown("### Your score snapshot")
    metric_cols = st.columns(5)
    for col, name in zip(metric_cols, INPUTS):
        col.metric(INPUTS[name][0], values[name], f"{values[name] - AVERAGES[name]:+.1f} vs study average", delta_color="off")

    st.markdown("### Input summary")
    summary = pd.DataFrame({
        "Psychological factor": [INPUTS[name][0] for name in INPUTS],
        "Entered score": [values[name] for name in INPUTS],
        "Study average": [AVERAGES[name] for name in INPUTS],
    })
    st.dataframe(summary, hide_index=True, use_container_width=True)

    report = row.assign(predicted_category=category, model_score=round(prob, 3))
    st.download_button(
        "⬇ Download prediction report",
        report.to_csv(index=False),
        file_name="impostor_phenomenon_prediction.csv",
        mime="text/csv",
        use_container_width=False,
    )

else:
    st.markdown('<div class="panel-title">About MindScope</div>', unsafe_allow_html=True)
    st.markdown('<div class="panel-subtitle">A student research demonstration using machine learning.</div>', unsafe_allow_html=True)
    a, b, c = st.columns(3)
    a.metric("Test accuracy", "75%")
    b.metric("Test ROC-AUC", "0.84")
    c.metric("Students in study", "261")

    with st.container(border=True):
        st.markdown("### How the prediction works")
        st.write("The application receives five psychological scale totals and passes them to a trained classification model. The model returns a score for the Higher category and assigns the corresponding Lower or Higher label.")
        st.markdown("### Model and dataset")
        st.markdown("""
        - **Model:** Gaussian Naive Bayes, trained with SMOTE to balance the classes.
        - **Categories:** Lower is a CIPS total of 60 or less; Higher is 61 or more.
        - **Input factors:** Perfectionism, self-efficacy, happiness, social identity and academic competition.
        - **Dataset:** Pákozdy et al. (2024), with 261 student participants.
        - **Reported influential factors:** Self-efficacy, happiness and perfectionism.
        """)
        st.markdown("### Important limitation")
        st.write("The model is based on a relatively small research sample. Its predictions may not generalise to all student populations and must not be used for diagnosis or high-stakes decisions.")
