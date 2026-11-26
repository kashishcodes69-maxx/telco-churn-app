"""Customer Risk Profile — detailed breakdown for the most recent prediction."""

from __future__ import annotations

import streamlit as st

from utils.components import empty_state, risk_card, section_title
from utils.model_loader import ModelArtifacts


def render(artifacts: ModelArtifacts) -> None:
    st.markdown(
        """
        <div class="tci-page-header">
            <h1>Customer Risk Profile</h1>
            <p>Detailed risk breakdown for the most recently predicted customer.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.write("")

    result = st.session_state.get("last_prediction_result")
    raw = st.session_state.get("last_prediction_raw")
    risk_factors = st.session_state.get("last_risk_factors", [])
    protective_factors = st.session_state.get("last_protective_factors", [])
    recommendations = st.session_state.get("last_recommendations", [])

    if result is None or raw is None:
        empty_state(
            "No prediction yet. Head to the **Churn Prediction** page, enter a customer's details, "
            "and click Predict Churn Risk to generate a profile here.",
            icon="\U0001F464",
        )
        return

    headline = "Customer is likely to churn" if result.predicted_class == 1 else "Customer is likely to stay"
    col1, col2 = st.columns([1, 2])
    with col1:
        risk_card(result.risk_level, headline, result.display_probability)
    with col2:
        st.markdown(
            f"""
            <div class="tci-card">
                <div style="display:flex; justify-content:space-between; flex-wrap:wrap; gap:18px;">
                    <div>
                        <div class="tci-kpi-label">Churn Probability</div>
                        <div class="tci-kpi-value">{result.display_probability*100:.1f}%</div>
                    </div>
                    <div>
                        <div class="tci-kpi-label">Risk Level</div>
                        <div class="tci-kpi-value" style="font-size:20px;">{result.risk_level}</div>
                    </div>
                    <div>
                        <div class="tci-kpi-label">Predicted Outcome</div>
                        <div class="tci-kpi-value" style="font-size:20px;">{"Churn" if result.predicted_class else "No Churn"}</div>
                    </div>
                    <div>
                        <div class="tci-kpi-label">Model Consensus</div>
                        <div class="tci-kpi-value" style="font-size:20px;">{result.consensus_votes_churn}/{result.consensus_total}</div>
                    </div>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    st.markdown("<div class='tci-divider'></div>", unsafe_allow_html=True)
    col_r, col_p = st.columns(2)
    with col_r:
        section_title("Risk Factors")
        if risk_factors:
            for f in risk_factors:
                st.markdown(f'<span class="tci-pill tci-pill-risk">&#10003; {f}</span>', unsafe_allow_html=True)
                st.write("")
        else:
            st.caption("No notable risk factors identified from the provided inputs.")
    with col_p:
        section_title("Protective Factors")
        if protective_factors:
            for f in protective_factors:
                st.markdown(f'<span class="tci-pill tci-pill-protect">&#10003; {f}</span>', unsafe_allow_html=True)
                st.write("")
        else:
            st.caption("No notable protective factors identified from the provided inputs.")

    st.markdown("<div class='tci-divider'></div>", unsafe_allow_html=True)
    section_title("Recommended Retention Actions", "Generated conditionally based on this customer's profile")
    for r in recommendations:
        st.markdown(f'<div class="tci-rec-item">\u2192 {r}</div>', unsafe_allow_html=True)

    st.markdown("<div class='tci-divider'></div>", unsafe_allow_html=True)
    st.markdown(
        f"""
        <div class="tci-card">
            <div class="tci-section-title" style="margin-top:0;">Potential Business Impact</div>
            <p style="color:#334155; font-size:14px; line-height:1.6;">
                Acquiring a new customer typically costs significantly more than retaining an existing one.
                A customer with a <b>{result.risk_level.lower()}</b> churn risk and
                {len(risk_factors)} identified risk factor(s) represents
                {"a priority for proactive retention outreach." if result.risk_level == "HIGH"
                  else "an opportunity for targeted engagement before risk increases." if result.risk_level == "MEDIUM"
                  else "a currently stable relationship worth maintaining with standard engagement."}
                Monthly billed value for this customer is approximately
                <b>${raw.get('Monthly Charges', 0):.2f}/month</b>.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    with st.expander("View raw customer attributes used for this prediction"):
        st.json(raw)
