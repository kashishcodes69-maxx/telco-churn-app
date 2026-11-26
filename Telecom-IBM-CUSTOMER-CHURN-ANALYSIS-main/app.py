"""
app.py
======
Telco Customer Churn Intelligence Platform — Streamlit entrypoint.

This file only handles page routing, layout shell (sidebar/CSS), and wiring
together the page-render functions. All ML/data logic lives in `utils/`.
"""

from __future__ import annotations

import streamlit as st

from utils.model_loader import ModelArtifactsError, artifacts_available, load_model_artifacts
from utils.styling import get_css

import pages_content.executive_dashboard as p_dashboard
import pages_content.churn_prediction as p_prediction
import pages_content.customer_risk_profile as p_risk
import pages_content.model_performance as p_perf
import pages_content.churn_analytics as p_analytics
import pages_content.whatif_simulator as p_whatif
import pages_content.about_project as p_about

st.set_page_config(
    page_title="Telco Churn Intelligence Platform",
    page_icon="\U0001F4CA",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(get_css(), unsafe_allow_html=True)

NAV_ITEMS = [
    ("Executive Dashboard", "\U0001F4C8"),
    ("Churn Prediction", "\U0001F3AF"),
    ("Customer Risk Profile", "\U0001F464"),
    ("Model Performance", "\U0001F9EA"),
    ("Churn Analytics", "\U0001F4CA"),
    ("What-If Simulator", "\U0001F52C"),
    ("About the Project", "\u2139\uFE0F"),
]


def render_sidebar() -> str:
    with st.sidebar:
        st.markdown(
            """
            <div class="tci-logo-wrap">
                <div class="tci-logo-badge">TCI</div>
                <div>
                    <div class="tci-logo-title">Telco Churn Intelligence</div>
                    <div class="tci-logo-sub">AI Retention Platform</div>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        labels = [f"{icon}  {name}" for name, icon in NAV_ITEMS]
        choice = st.radio("Navigate", labels, label_visibility="collapsed")
        selected = choice.split("  ", 1)[1]

        st.markdown(
            """
            <div class="tci-sidebar-footer">
                <span class="tci-badge-pill">ML Powered</span>
                <span class="tci-badge-pill">IBM Telco Dataset</span>
            </div>
            """,
            unsafe_allow_html=True,
        )
    return selected


def main() -> None:
    page = render_sidebar()

    if not artifacts_available():
        st.error(
            "**Model files not found.** Please place the trained models inside the "
            "`churn_models/` directory:\n\n"
            "- `logistic_regression.pkl`\n- `naive_bayes.pkl`\n- `knn.pkl`\n"
            "- `scaler.pkl`\n- `selected_features.pkl`\n\n"
            "(or a single `churn_model_package.pkl` containing all of the above)."
        )
        st.stop()

    try:
        artifacts = load_model_artifacts()
    except ModelArtifactsError as e:
        st.error(str(e))
        st.stop()
    except Exception as e:
        st.error(f"Failed to load model artifacts due to an unexpected error: {e}")
        st.stop()

    if page == "Executive Dashboard":
        p_dashboard.render()
    elif page == "Churn Prediction":
        p_prediction.render(artifacts)
    elif page == "Customer Risk Profile":
        p_risk.render(artifacts)
    elif page == "Model Performance":
        p_perf.render(artifacts)
    elif page == "Churn Analytics":
        p_analytics.render()
    elif page == "What-If Simulator":
        p_whatif.render(artifacts)
    elif page == "About the Project":
        p_about.render()


if __name__ == "__main__":
    main()
