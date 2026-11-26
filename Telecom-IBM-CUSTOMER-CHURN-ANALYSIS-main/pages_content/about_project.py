"""About the Project — professional project documentation page."""

from __future__ import annotations

import streamlit as st

PIPELINE_STEPS = [
    "Data Collection", "Preprocessing", "EDA", "Feature Engineering", "Encoding",
    "Standardization", "Feature Selection", "Model Training", "Evaluation", "Prediction",
]

SKILLS = [
    "Machine Learning", "Classification", "Feature Engineering", "Feature Selection",
    "Data Visualization", "Model Evaluation", "Python", "Streamlit", "Business Analytics",
]


def render() -> None:
    st.markdown(
        """
        <div class="tci-hero">
            <h1>Predict. Understand. Retain.</h1>
            <p>AI-powered customer churn intelligence for proactive retention.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    col1, col2 = st.columns(2)
    with col1:
        st.markdown(
            """
            <div class="tci-card">
                <div class="tci-section-title" style="margin-top:0;">Project</div>
                <p>Telco Customer Churn Intelligence Platform</p>
                <div class="tci-section-title">Dataset</div>
                <p>IBM Telco Customer Churn Dataset</p>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with col2:
        st.markdown(
            """
            <div class="tci-card">
                <div class="tci-section-title" style="margin-top:0;">Tech Stack</div>
                <p>Python &middot; Pandas &middot; NumPy &middot; Scikit-learn &middot; Matplotlib &middot;
                Seaborn &middot; Plotly &middot; Streamlit</p>
                <div class="tci-section-title">ML Models</div>
                <p>Logistic Regression &middot; Gaussian Naive Bayes &middot; K-Nearest Neighbors</p>
            </div>
            """,
            unsafe_allow_html=True,
        )

    st.markdown("<div class='tci-divider'></div>", unsafe_allow_html=True)
    st.markdown('<div class="tci-section-title">ML Pipeline</div>', unsafe_allow_html=True)
    cols = st.columns(len(PIPELINE_STEPS))
    for col, step in zip(cols, PIPELINE_STEPS):
        with col:
            st.markdown(
                f"""<div style="text-align:center; padding:10px 4px; background:white; border:1px solid #E2E8F0;
                border-radius:10px; font-size:11.5px; font-weight:600; color:#334155;">{step}</div>""",
                unsafe_allow_html=True,
            )

    st.markdown("<div class='tci-divider'></div>", unsafe_allow_html=True)
    st.markdown('<div class="tci-section-title">Skills Demonstrated</div>', unsafe_allow_html=True)
    pill_html = "".join(
        f'<span class="tci-pill" style="background:rgba(79,70,229,0.08); color:#4F46E5; margin:3px;">{s}</span>'
        for s in SKILLS
    )
    st.markdown(f"<div>{pill_html}</div>", unsafe_allow_html=True)

    st.markdown("<div class='tci-divider'></div>", unsafe_allow_html=True)
    st.markdown(
        """
        <div class="tci-card">
            <div class="tci-section-title" style="margin-top:0;">How Predictions Work</div>
            <p style="color:#334155; font-size:14px; line-height:1.7;">
                The app loads the three models trained in <code>churn_analysis.ipynb</code> directly from
                <code>churn_models/*.pkl</code> — no retraining happens inside the UI. A customer's raw,
                human-readable inputs are converted through the exact same cleaning, feature engineering
                (Avg Monthly Spend, Tenure Group, Total Services, Has Internet, Has Phone), one-hot encoding,
                and standardization steps used during training, then passed through the saved
                <code>selected_features.pkl</code> list before reaching each model. Model Performance metrics
                are computed live against a reproducible train/test split of the dataset — nothing is hardcoded.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )
