
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import streamlit as st
from dashboard.views import (
    crypto_lab,
    dataset_explorer,
    live_analyzer,
    ml_evaluation,
    overview,
    reports_view,
)

st.set_page_config(
    page_title="BitScope | Cryptographic Randomness Lab",
    page_icon="🔬",
    layout="wide",
    initial_sidebar_state="expanded",
)

CSS_PATH = ROOT / "dashboard" / "assets" / "styles.css"

if CSS_PATH.exists():
    st.markdown(
        f"<style>{CSS_PATH.read_text(encoding='utf-8')}</style>",
        unsafe_allow_html=True,
    )

with st.sidebar:
    st.markdown("# 🔬 BitScope")
    st.caption("CRYPTOGRAPHIC RANDOMNESS LAB")
    st.divider()

    page = st.radio(
        "LAB MODULES",
        [
            "Lab Overview",
            "Dataset & Features",
            "ML Evaluation",
            "Live Sequence Analyzer",
            "Cryptographic Impact Lab",
            "Reports & Verification",
        ],
    )

    st.divider()
    st.caption("EXPERIMENT")
    st.markdown("**Learning-assisted randomness analysis**")
    st.caption("Controlled datasets · Local inference · Reproducible demos")
    st.divider()
    st.caption("BitScope · Academic Research Project")

if page == "Lab Overview":
    overview.render()
elif page == "Dataset & Features":
    dataset_explorer.render()
elif page == "ML Evaluation":
    ml_evaluation.render()
elif page == "Live Sequence Analyzer":
    live_analyzer.render()
elif page == "Cryptographic Impact Lab":
    crypto_lab.render()
elif page == "Reports & Verification":
    reports_view.render()