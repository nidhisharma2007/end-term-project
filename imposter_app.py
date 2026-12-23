from pathlib import Path

import joblib
import pandas as pd
import streamlit as st

HERE = Path(__file__).parent

st.set_page_config(page_title="Impostor Phenomenon Predictor", page_icon="🎓", layout="wide")

st.markdown("""
<style>
.block-container {max-width: 1100px; padding-top: 3.5rem;}
.hero {background: linear-gradient(120deg, #312e81, #0f766e); color: white;
       padding: 1.8rem 2rem; border-radius: 16px; margin-bottom: 1.2rem;}
.hero h1 {color: white; font-size: 2rem; margin: 0; padding: 0;}
.hero p {margin: .5rem 0 0; opacity: .9;}
.result {border-radius: 16px; padding: 1.5rem; text-align: center; color: white;}
.result .label {font-size: .95rem; opacity: .9;}
.result .value {font-size: 2.6rem; font-weight: 700; line-height: 1.3;}
</style>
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

# study averages from the notebook's summary statistics
AVERAGES = {"perfectionism": 43.4, "self_efficacy": 28.8, "happiness": 26.1,
            "social_identity": 18.8, "competition": 6.5}

for name, spec in INPUTS.items():
    st.session_state.setdefault(name, spec[3])


def load_example(values):
    for name, value in zip(INPUTS, values):
        st.session_state[name] = value


st.markdown("""
<div class="hero">
  <h1>🎓 Impostor Phenomenon Predictor</h1>
  <p>Move the sliders to see whether a student's profile falls in the lower or higher category.</p>
</div>
""", unsafe_allow_html=True)

predict_tab, about_tab = st.tabs(["Predict", "About the model"])

with predict_tab:
    left, right = st.columns([3, 2], gap="large")

    with left:
        st.subheader("Student scores")
        for col, (title, values) in zip(st.columns(3), EXAMPLES.items()):
            col.button(title, on_click=load_example, args=(values,), width="stretch")
        with st.container(border=True):
            values = {name: st.slider(label, lo, hi, key=name, help=tip)
                      for name, (label, lo, hi, _, tip) in INPUTS.items()}

    row = pd.DataFrame([values])[features]
    prob = float(model.predict_proba(row)[0, 1])
    higher = prob >= 0.5
    category, colour = ("Higher", "#c2410c") if higher else ("Lower", "#0f766e")

    with right:
        st.subheader("Result")
        st.markdown(f"""
<div class="result" style="background:{colour}">
  <div class="label">Predicted category</div>
  <div class="value">{category}</div>
  <div class="label">Model score for 'Higher': {prob:.2f}</div>
</div>
""", unsafe_allow_html=True)
        st.write("")
        st.progress(prob)
        st.caption("0 = lower, 1 = higher. The score is not an exact probability: "
                   "this model tends to give values close to 0 or 1.")
        if higher:
            st.info("Feelings of self-doubt are common among students. A mentor or "
                    "university counsellor can be a good person to talk to.")
        st.warning("Research demo only. This is not a psychological diagnosis.")

    st.divider()
    st.subheader("Compared with the study average")
    for col, name in zip(st.columns(5), INPUTS):
        col.metric(INPUTS[name][0], values[name],
                   f"{values[name] - AVERAGES[name]:+.1f} vs average", delta_color="off")

    report = row.assign(predicted_category=category, model_score=round(prob, 3))
    st.download_button("⬇️ Download this result", report.to_csv(index=False),
                       file_name="prediction.csv", mime="text/csv")

with about_tab:
    a, b, c = st.columns(3)
    a.metric("Test accuracy", "75%")
    b.metric("Test ROC-AUC", "0.84")
    c.metric("Students in study", "261")
    st.markdown("""
- **Model:** Gaussian Naive Bayes, trained with SMOTE to balance the classes.
- **Categories:** lower is a CIPS total of 60 or less; higher is 61 or more.
- **Most influential factors:** self-efficacy, happiness and perfectionism.
- **Data:** Pákozdy et al. (2024). Results may not apply to all university students.
""")
