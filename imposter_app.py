from pathlib import Path

import joblib
import pandas as pd
import streamlit as st

HERE = Path(__file__).parent

st.set_page_config(page_title="Impostor Phenomenon Predictor")


@st.cache_resource
def load_artifacts():
    model = joblib.load(HERE / "impostor_model.pkl")
    features = joblib.load(HERE / "impostor_features.pkl")
    return model, features


st.title("Impostor Phenomenon Predictor")
st.write("Enter a student's five scale totals to predict the lower or higher category.")
st.warning("Research demo from a small sample (261 students). It is not a psychological diagnosis.")

model, features = load_artifacts()

# label, minimum, maximum, starting value (allowed ranges from the notebook)
INPUTS = {
    "perfectionism": ("Perfectionism (BTPS total)", 16, 80, 43),
    "self_efficacy": ("Self-efficacy (NGSE sum)", 8, 40, 29),
    "happiness": ("Happiness (OHS sum)", 8, 48, 26),
    "social_identity": ("Social identity", 5, 25, 19),
    "competition": ("Academic competition", 2, 10, 6),
}

with st.form("student"):
    values = {name: st.slider(label, lo, hi, start)
              for name, (label, lo, hi, start) in INPUTS.items()}
    submitted = st.form_submit_button("Predict")

if submitted:
    row = pd.DataFrame([values])[features]
    prob = float(model.predict_proba(row)[0, 1])
    category = "Higher" if prob >= 0.5 else "Lower"

    st.subheader(f"Predicted category: {category}")
    st.metric("Model score for 'Higher'", f"{prob:.2f}")
    st.progress(prob)
    st.caption("The score is not an exact probability: this Naive Bayes model tends "
               "to give values close to 0 or 1.")
