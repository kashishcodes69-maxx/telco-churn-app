"""What-If Simulator — interactively adjust customer attributes and see churn
probability update in real time."""

from __future__ import annotations

import plotly.graph_objects as go
import streamlit as st

from utils.components import section_title
from utils.constants import CATEGORICAL_OPTIONS, COLORS
from utils.model_loader import ModelArtifacts
from utils.prediction import build_prediction_result

DEFAULT_BASELINE = {
    "Gender": "Female", "Senior Citizen": "No", "Partner": "No", "Dependents": "No",
    "Tenure Months": 3, "Phone Service": "Yes", "Multiple Lines": "No",
    "Internet Service": "Fiber optic", "Online Security": "No", "Online Backup": "No",
    "Device Protection": "No", "Tech Support": "No", "Streaming TV": "No", "Streaming Movies": "No",
    "Contract": "Month-to-month", "Paperless Billing": "Yes", "Payment Method": "Electronic check",
    "Monthly Charges": 85.0, "Total Charges": 255.0,
}


def render(artifacts: ModelArtifacts) -> None:
    st.markdown(
        """
        <div class="tci-page-header">
            <h1>What-If Churn Simulator</h1>
            <p>Adjust a customer's attributes and instantly see how churn risk changes.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.write("")

    baseline = st.session_state.get("last_prediction_raw", DEFAULT_BASELINE)

    col_current, col_sim = st.columns(2)

    with col_current:
        section_title("Current Profile", "From your last prediction, or a sample profile")
        st.json({k: baseline[k] for k in ["Contract", "Tenure Months", "Monthly Charges",
                                           "Internet Service", "Tech Support", "Online Security",
                                           "Payment Method"]})

    with col_sim:
        section_title("Simulated Changes", "Adjust these and compare")
        sim = dict(baseline)
        sim["Contract"] = st.selectbox("Contract", CATEGORICAL_OPTIONS["Contract"],
                                        index=CATEGORICAL_OPTIONS["Contract"].index(baseline["Contract"]))
        sim["Tenure Months"] = st.slider("Tenure (months)", 0, 72, int(baseline["Tenure Months"]))
        sim["Monthly Charges"] = st.slider("Monthly Charges ($)", 0.0, 200.0, float(baseline["Monthly Charges"]))
        sim["Internet Service"] = st.selectbox(
            "Internet Service", CATEGORICAL_OPTIONS["Internet Service"],
            index=CATEGORICAL_OPTIONS["Internet Service"].index(baseline["Internet Service"]),
        )
        internet_disabled = sim["Internet Service"] == "No"
        sub_opts = ["No internet service"] if internet_disabled else ["No", "Yes"]
        cur_tech = baseline["Tech Support"] if baseline["Tech Support"] in sub_opts else sub_opts[0]
        cur_sec = baseline["Online Security"] if baseline["Online Security"] in sub_opts else sub_opts[0]
        sim["Tech Support"] = st.selectbox("Tech Support", sub_opts, index=sub_opts.index(cur_tech), disabled=internet_disabled)
        sim["Online Security"] = st.selectbox("Online Security", sub_opts, index=sub_opts.index(cur_sec), disabled=internet_disabled)
        if internet_disabled:
            for c in ["Online Backup", "Device Protection", "Streaming TV", "Streaming Movies"]:
                sim[c] = "No internet service"
        sim["Payment Method"] = st.selectbox(
            "Payment Method", CATEGORICAL_OPTIONS["Payment Method"],
            index=CATEGORICAL_OPTIONS["Payment Method"].index(baseline["Payment Method"]),
        )
        sim["Total Charges"] = sim["Monthly Charges"] * max(sim["Tenure Months"], 1)

    try:
        result_before = build_prediction_result(baseline, artifacts, selected_model="Model Consensus")
        result_after = build_prediction_result(sim, artifacts, selected_model="Model Consensus")
    except Exception as e:
        st.error(f"Simulation failed: {e}")
        return

    before_pct = result_before.display_probability * 100
    after_pct = result_after.display_probability * 100
    delta = before_pct - after_pct

    st.markdown("<div class='tci-divider'></div>", unsafe_allow_html=True)
    section_title("Churn Probability: Before vs After")

    c1, c2, c3 = st.columns(3)
    with c1:
        st.markdown(
            f"""<div class="tci-kpi-card"><div class="tci-kpi-label">Current</div>
            <div class="tci-kpi-value">{before_pct:.1f}%</div>
            <div class="tci-kpi-delta" style="color:#64748B;">{result_before.risk_level} risk</div></div>""",
            unsafe_allow_html=True,
        )
    with c2:
        st.markdown(
            f"""<div class="tci-kpi-card"><div class="tci-kpi-label">After Changes</div>
            <div class="tci-kpi-value">{after_pct:.1f}%</div>
            <div class="tci-kpi-delta" style="color:#64748B;">{result_after.risk_level} risk</div></div>""",
            unsafe_allow_html=True,
        )
    with c3:
        color = COLORS["success"] if delta > 0 else (COLORS["danger"] if delta < 0 else "#64748B")
        direction = "reduction" if delta > 0 else ("increase" if delta < 0 else "change")
        st.markdown(
            f"""<div class="tci-kpi-card"><div class="tci-kpi-label">Potential Risk {direction.capitalize()}</div>
            <div class="tci-kpi-value" style="color:{color};">{abs(delta):.1f} pts</div>
            <div class="tci-kpi-delta" style="color:{color};">percentage points</div></div>""",
            unsafe_allow_html=True,
        )

    fig = go.Figure(go.Bar(
        x=["Current", "After Changes"], y=[before_pct, after_pct],
        marker_color=[COLORS["danger"] if before_pct >= 60 else COLORS["warning"] if before_pct >= 30 else COLORS["success"],
                      COLORS["danger"] if after_pct >= 60 else COLORS["warning"] if after_pct >= 30 else COLORS["success"]],
        text=[f"{before_pct:.1f}%", f"{after_pct:.1f}%"], textposition="outside",
    ))
    fig.update_layout(height=340, yaxis_range=[0, 100], yaxis_title="Churn Probability (%)",
                       margin=dict(l=10, r=10, t=20, b=10),
                       paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                       font={"family": "Inter"})
    st.plotly_chart(fig, use_container_width=True)

    st.caption(
        "Probabilities use **Model Consensus** (average of Logistic Regression, Naive Bayes, and KNN). "
        "This simulator is illustrative — it re-runs the trained models on hypothetical inputs and does "
        "not represent a causal guarantee of outcome."
    )
