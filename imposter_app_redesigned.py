from pathlib import Path
import joblib
import pandas as pd
import streamlit as st

HERE = Path(__file__).parent

st.set_page_config(
    page_title="Impostor Phenomenon Predictor",
    page_icon="🧠",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Animated background, glowing particles, glass panels and responsive layout.
st.markdown(r"""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Space+Grotesk:wght@500;600;700&display=swap');
:root{--text:#f7f2ff;--muted:#c0b8d9;--purple:#a66bff;--pink:#ff5cc8;--cyan:#53e7e1;}
html,body,[data-testid="stAppViewContainer"]{background:#070719!important;color:var(--text)!important;font-family:'DM Sans',sans-serif}
.stApp{background:radial-gradient(ellipse at 12% 18%,rgba(107,52,202,.32),transparent 32%),radial-gradient(ellipse at 88% 22%,rgba(25,112,185,.23),transparent 31%),radial-gradient(ellipse at 54% 92%,rgba(183,44,151,.22),transparent 36%),#070719!important;overflow:hidden}
/* Moving light fields */
.stApp:before{content:"";position:fixed;inset:-45%;z-index:0;pointer-events:none;background:conic-gradient(from 0deg,transparent 0 12%,rgba(134,72,255,.17) 18%,transparent 27% 48%,rgba(52,215,222,.12) 55%,transparent 65% 82%,rgba(255,75,190,.13) 90%,transparent);filter:blur(65px);animation:auroraMove 28s linear infinite}
.stApp:after{content:"";position:fixed;inset:0;z-index:0;pointer-events:none;opacity:.7;background-image:radial-gradient(2px 2px at 8% 20%,#f3b5ff 98%,transparent),radial-gradient(2px 2px at 19% 78%,#7feaff 98%,transparent),radial-gradient(2px 2px at 39% 41%,#d8a6ff 98%,transparent),radial-gradient(2px 2px at 62% 16%,#ff8cdb 98%,transparent),radial-gradient(2px 2px at 77% 66%,#9d8cff 98%,transparent),radial-gradient(2px 2px at 91% 33%,#75e9e1 98%,transparent),radial-gradient(1.5px 1.5px at 52% 87%,#fff 98%,transparent);background-size:420px 360px;animation:starTravel 34s linear infinite}
@keyframes auroraMove{0%{transform:rotate(0deg) scale(1)}50%{transform:rotate(180deg) scale(1.12)}100%{transform:rotate(360deg) scale(1)}}
@keyframes starTravel{0%{background-position:0 0}100%{background-position:130px -360px}}
@keyframes driftA{0%,100%{transform:translate3d(0,0,0)}50%{transform:translate3d(28px,-35px,0)}}
@keyframes driftB{0%,100%{transform:translate3d(0,0,0)}50%{transform:translate3d(-25px,30px,0)}}
@keyframes glowPulse{0%,100%{box-shadow:0 0 18px rgba(166,107,255,.18)}50%{box-shadow:0 0 38px rgba(255,92,200,.32)}}
@keyframes gradientFlow{0%,100%{background-position:0% 50%}50%{background-position:100% 50%}}
@keyframes reveal{from{opacity:0;transform:translateY(14px)}to{opacity:1;transform:translateY(0)}}
/* Additional floating orbs: intentionally visible behind the content */
.bg-orb{position:fixed;z-index:0;pointer-events:none;border-radius:50%;filter:blur(2px);mix-blend-mode:screen}
.orb-one{width:230px;height:230px;top:18%;right:7%;background:radial-gradient(circle,rgba(155,82,255,.28),rgba(155,82,255,0) 70%);animation:driftA 12s ease-in-out infinite}
.orb-two{width:190px;height:190px;bottom:8%;left:19%;background:radial-gradient(circle,rgba(47,222,220,.22),rgba(47,222,220,0) 70%);animation:driftB 15s ease-in-out infinite}
.orb-three{width:150px;height:150px;top:58%;right:34%;background:radial-gradient(circle,rgba(255,78,190,.18),rgba(255,78,190,0) 70%);animation:driftA 17s ease-in-out infinite reverse}
/* Keep actual app above decorative layers */
[data-testid="stHeader"]{background:transparent!important}
[data-testid="stAppViewContainer"]>.main,.block-container,[data-testid="stSidebar"]{position:relative;z-index:2}
.block-container{max-width:1450px;padding-top:1.35rem;padding-bottom:3rem}
h1,h2,h3{font-family:'Space Grotesk',sans-serif!important;color:#fff!important;letter-spacing:-.025em}
p,label,[data-testid="stCaptionContainer"]{color:var(--muted)}
/* Sidebar */
[data-testid="stSidebar"]{background:linear-gradient(180deg,rgba(12,10,39,.97),rgba(8,12,34,.96))!important;border-right:1px solid rgba(173,135,255,.24)}
[data-testid="stSidebar"] *{color:#eee8ff}
/* Header */
.hero{position:relative;overflow:hidden;padding:2rem 2.2rem;margin:.1rem 0 1.5rem;border:1px solid rgba(181,143,255,.34);border-radius:25px;background:linear-gradient(110deg,rgba(66,35,131,.88),rgba(20,42,102,.82),rgba(110,35,116,.82));background-size:220% 220%;animation:gradientFlow 12s ease infinite,glowPulse 8s ease-in-out infinite;backdrop-filter:blur(16px)}
.hero:after{content:'✧';position:absolute;right:7%;top:-54px;font-size:205px;color:rgba(228,207,255,.16);text-shadow:0 0 35px rgba(179,119,255,.55);animation:driftA 8s ease-in-out infinite}
.kicker{font-size:.76rem;letter-spacing:.19em;text-transform:uppercase;font-weight:700;color:#e0c6ff;margin-bottom:.55rem}
.hero h1{font-size:clamp(2rem,3vw,3.1rem);margin:0;line-height:1.12}
.hero p{font-size:1rem;color:#e3dcff;margin:.7rem 0 0;max-width:760px}
/* Panels */
[data-testid="stVerticalBlockBorderWrapper"]{background:linear-gradient(145deg,rgba(27,23,67,.86),rgba(12,17,48,.84))!important;border:1px solid rgba(169,139,255,.27)!important;border-radius:21px!important;box-shadow:0 16px 45px rgba(0,0,0,.22),inset 0 1px rgba(255,255,255,.05);backdrop-filter:blur(17px)}
.panel-heading{font-family:'Space Grotesk',sans-serif;font-size:1.28rem;font-weight:700;color:#fff;margin:0 0 .25rem}
.panel-caption{color:#bdb5dc;font-size:.9rem;margin-bottom:1rem}
/* Slider styling */
[data-testid="stSlider"] [data-baseweb="slider"] div[role="slider"]{background:#fff!important;border:3px solid #a66bff!important;box-shadow:0 0 14px rgba(178,112,255,.9)!important}
[data-testid="stSlider"] [data-baseweb="slider"]>div>div{background:linear-gradient(90deg,#7650ff,#e65acb)!important}
[data-testid="stSlider"] [data-testid="stTickBar"]{background:rgba(255,255,255,.13)!important}
/* Buttons */
.stButton>button,.stDownloadButton>button{border:1px solid rgba(191,151,255,.45)!important;border-radius:13px!important;color:#fff!important;background:rgba(91,66,157,.35)!important;min-height:2.7rem;font-weight:700!important;transition:all .22s ease!important}
.stButton>button:hover,.stDownloadButton>button:hover{border-color:#f2b5ff!important;box-shadow:0 0 24px rgba(169,98,255,.48)!important;transform:translateY(-2px)}
/* Highlight primary action */
.stButton>button[kind="primary"]{background:linear-gradient(100deg,#7445ed,#bd42ca,#f04eaa)!important;background-size:220% 220%!important;animation:gradientFlow 4s ease infinite,glowPulse 3s ease-in-out infinite;border:0!important}
/* Result panel */
.result{position:relative;overflow:hidden;border-radius:21px;padding:1.55rem;border:1px solid rgba(255,255,255,.22);box-shadow:0 12px 35px rgba(0,0,0,.24);backdrop-filter:blur(17px);animation:reveal .65s ease-out}
.result:after{content:'✦';position:absolute;right:15px;top:-35px;font-size:125px;color:rgba(255,255,255,.10);animation:driftB 7s ease-in-out infinite}
.result-label{font-size:.9rem;color:rgba(255,255,255,.78)}
.result-value{font-family:'Space Grotesk',sans-serif;font-size:2.9rem;font-weight:700;line-height:1.25;color:#fff}
.result-score{font-size:2.1rem;font-weight:700;color:#fff}
.result-note{font-size:.84rem;color:rgba(255,255,255,.78);margin-top:.3rem}
[data-testid="stMetric"]{background:rgba(31,26,75,.72);border:1px solid rgba(165,139,255,.23);border-radius:15px;padding:12px 14px}
[data-testid="stMetricLabel"]{color:#c8bee8!important}[data-testid="stMetricValue"]{color:#fff!important}
button[data-baseweb="tab"]{color:#d0c5ee!important}button[data-baseweb="tab"][aria-selected="true"]{color:#f4c8ff!important}
[data-testid="stAlert"]{border-radius:14px;background:rgba(42,35,88,.78)}
hr{border-color:rgba(170,145,230,.2)!important}
@media(max-width:850px){.block-container{padding:1rem .8rem 2rem}.hero{padding:1.5rem}.hero:after{right:-20px;font-size:125px}}
@media(prefers-reduced-motion:reduce){*,*:before,*:after{animation-duration:.01ms!important;animation-iteration-count:1!important;scroll-behavior:auto!important}}
</style>
<div class="bg-orb orb-one"></div><div class="bg-orb orb-two"></div><div class="bg-orb orb-three"></div>
""", unsafe_allow_html=True)


@st.cache_resource
def load_artifacts():
    model = joblib.load(HERE / "impostor_model.pkl")
    features = joblib.load(HERE / "impostor_features.pkl")
    return model, features


model, features = load_artifacts()

INPUTS = {
    "perfectionism": ("Perfectionism", 16, 80, 43, "BTPS total score"),
    "self_efficacy": ("Self-efficacy", 8, 40, 29, "NGSE sum score"),
    "happiness": ("Happiness", 8, 48, 26, "OHS sum score"),
    "social_identity": ("Social identity", 5, 25, 19, "Social identity sum score"),
    "competition": ("Academic competition", 2, 10, 6, "Competition sum score"),
}
EXAMPLES = {
    "Example A": (60, 20, 18, 15, 6),
    "Example B": (28, 35, 34, 20, 6),
    "Reset": tuple(v[3] for v in INPUTS.values()),
}
AVERAGES = {"perfectionism": 43.4, "self_efficacy": 28.8, "happiness": 26.1,
            "social_identity": 18.8, "competition": 6.5}

for key, spec in INPUTS.items():
    st.session_state.setdefault(key, spec[3])


def load_example(values):
    for key, value in zip(INPUTS, values):
        st.session_state[key] = value


with st.sidebar:
    st.markdown("""
    <div style="padding:.7rem 0 1.2rem">
      <div style="font-family:'Space Grotesk';font-size:1.35rem;font-weight:700;color:#fff">🧠 Impostor Phenomenon</div>
      <div style="font-size:.82rem;color:#aaa0cf;margin-top:.2rem">Machine Learning Prediction</div>
    </div>
    """, unsafe_allow_html=True)
    page = st.radio("", ["Assessment", "About the project"], label_visibility="collapsed")
    st.markdown("""
    <div style="margin-top:2rem;padding:1rem;border:1px solid rgba(170,135,255,.28);border-radius:16px;background:rgba(43,30,89,.48)">
      <div style="font-weight:700;color:#e0c4ff;margin-bottom:.45rem">Research disclaimer</div>
      <div style="font-size:.83rem;line-height:1.6;color:#c9c0e2">For research and educational purposes only. This tool does not provide a psychological diagnosis.</div>
    </div>
    <div style="margin-top:1.4rem;font-size:.78rem;color:#9e94bd">Research sample · 261 students</div>
    """, unsafe_allow_html=True)

st.markdown("""
<div class="hero">
  <div class="kicker">Machine learning · Student research</div>
  <h1>Impostor Phenomenon Predictor</h1>
  <p>Enter five psychological scale totals and explore the model's predicted category. The interface is designed for research demonstration, not diagnosis.</p>
</div>
""", unsafe_allow_html=True)

if page == "Assessment":
    left, right = st.columns([1.02, 1], gap="large")
    with left:
        st.markdown('<div class="panel-heading">✧ Assessment inputs</div><div class="panel-caption">Adjust each scale total using the sliders.</div>', unsafe_allow_html=True)
        b1, b2, b3 = st.columns(3)
        b1.button("Example A", on_click=load_example, args=(EXAMPLES["Example A"],), use_container_width=True)
        b2.button("Example B", on_click=load_example, args=(EXAMPLES["Example B"],), use_container_width=True)
        b3.button("↺ Reset", on_click=load_example, args=(EXAMPLES["Reset"],), use_container_width=True)
        with st.container(border=True):
            values = {}
            for key, (label, low, high, _, help_text) in INPUTS.items():
                values[key] = st.slider(label, low, high, key=key, help=help_text)
            st.markdown("<div style='text-align:center;color:#bdb5dc;font-size:.82rem;padding-top:.6rem'>Prediction updates automatically when you adjust a score.</div>", unsafe_allow_html=True)

    row = pd.DataFrame([values])[features]
    prob = float(model.predict_proba(row)[0, 1])
    higher = prob >= 0.5
    category = "Higher" if higher else "Lower"
    result_colour = ("linear-gradient(135deg,rgba(157,48,143,.97),rgba(83,45,159,.97))" if higher
                     else "linear-gradient(135deg,rgba(13,139,135,.97),rgba(37,83,158,.97))")
    result_icon = "✦" if higher else "✓"

    with right:
        st.markdown('<div class="panel-heading">✧ Prediction result</div><div class="panel-caption">Model output based on the entered scale totals.</div>', unsafe_allow_html=True)
        st.markdown(f"""
        <div class="result" style="background:{result_colour}">
          <div style="display:flex;align-items:center;justify-content:space-between;gap:1rem;flex-wrap:wrap;position:relative;z-index:1">
            <div><div class="result-label">Predicted category</div><div class="result-value">{result_icon} {category}</div><div class="result-note">Impostor phenomenon level</div></div>
            <div style="min-width:130px;border-left:1px solid rgba(255,255,255,.25);padding-left:1.2rem"><div class="result-label">Model score · Higher</div><div class="result-score">{prob:.2f}</div><div class="result-note">Model output from 0 to 1</div></div>
          </div>
        </div>
        """, unsafe_allow_html=True)
        st.write("")
        st.markdown("**Lower IP**　　　　　　　　　　　　　　　　　 **Higher IP**")
        st.progress(prob)
        st.caption("This is the model's score for the Higher category, not a calibrated probability.")
        if higher:
            st.info("If these results reflect concerns you are experiencing, consider speaking with a trusted mentor or university counsellor.")
        else:
            st.success("The model places this set of scores in the Lower category.")
        st.warning("Research demonstration only. This prediction is not a psychological diagnosis.")

    st.markdown("### Score overview")
    metric_cols = st.columns(5)
    for col, key in zip(metric_cols, INPUTS):
        col.metric(INPUTS[key][0], values[key], f"{values[key] - AVERAGES[key]:+.1f} vs study average", delta_color="off")

    summary = pd.DataFrame({"Psychological factor": [INPUTS[k][0] for k in INPUTS],
                            "Entered score": [values[k] for k in INPUTS],
                            "Study average": [AVERAGES[k] for k in INPUTS]})
    with st.expander("View input summary"):
        st.dataframe(summary, hide_index=True, use_container_width=True)

    report = row.assign(predicted_category=category, model_score=round(prob, 3))
    st.download_button("↓ Download prediction report", report.to_csv(index=False),
                       file_name="impostor_phenomenon_prediction.csv", mime="text/csv")
else:
    st.markdown('<div class="panel-heading">About the project</div><div class="panel-caption">A machine-learning research demonstration for exploring impostor phenomenon categories.</div>', unsafe_allow_html=True)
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
        st.markdown("### Limitations")
        st.write("The model is based on a relatively small research sample. Its predictions may not generalise to all student populations and must not be used for diagnosis or high-stakes decisions.")
