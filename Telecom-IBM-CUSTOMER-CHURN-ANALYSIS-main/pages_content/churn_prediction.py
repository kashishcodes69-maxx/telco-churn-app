"""Churn Prediction — main ML prediction interface with multi-model ensemble."""

from __future__ import annotations

import plotly.graph_objects as go
import streamlit as st

from utils.components import probability_gauge, risk_card, section_title
from utils.constants import CATEGORICAL_OPTIONS, COLORS
from utils.model_loader import ModelArtifacts
from utils.prediction import build_prediction_result, generate_recommendations, identify_risk_factors
from utils.preprocessing import validate_inputs
from utils.report_generator import build_csv_report, build_pdf_report, build_txt_report


def _collect_inputs() -> dict:
    st.markdown('<div class="tci-section-title">Customer Profile</div>', unsafe_allow_html=True)
    c1, c2, c3, c4, c5 = st.columns(5)
    with c1:
        gender = st.selectbox("Gender", CATEGORICAL_OPTIONS["Gender"])
    with c2:
        senior = st.selectbox("Senior Citizen", CATEGORICAL_OPTIONS["Senior Citizen"])
    with c3:
        partner = st.selectbox("Partner", CATEGORICAL_OPTIONS["Partner"])
    with c4:
        dependents = st.selectbox("Dependents", CATEGORICAL_OPTIONS["Dependents"])
    with c5:
        tenure = st.slider("Tenure (months)", 0, 72, 12, help="How many months the customer has stayed.")

    st.markdown('<div class="tci-section-title" style="margin-top:18px;">Services</div>', unsafe_allow_html=True)
    c1, c2, c3 = st.columns(3)
    with c1:
        phone_service = st.selectbox("Phone Service", CATEGORICAL_OPTIONS["Phone Service"])
        multiple_lines_opts = ["No phone service"] if phone_service == "No" else ["No", "Yes"]
        multiple_lines = st.selectbox("Multiple Lines", multiple_lines_opts, disabled=(phone_service == "No"))
        internet_service = st.selectbox("Internet Service", CATEGORICAL_OPTIONS["Internet Service"])
    with c2:
        sub_opts = ["No internet service"] if internet_service == "No" else ["No", "Yes"]
        online_security = st.selectbox("Online Security", sub_opts, disabled=(internet_service == "No"))
        online_backup = st.selectbox("Online Backup", sub_opts, disabled=(internet_service == "No"))
        device_protection = st.selectbox("Device Protection", sub_opts, disabled=(internet_service == "No"))
    with c3:
        tech_support = st.selectbox("Tech Support", sub_opts, disabled=(internet_service == "No"))
        streaming_tv = st.selectbox("Streaming TV", sub_opts, disabled=(internet_service == "No"))
        streaming_movies = st.selectbox("Streaming Movies", sub_opts, disabled=(internet_service == "No"))

    st.markdown('<div class="tci-section-title" style="margin-top:18px;">Billing</div>', unsafe_allow_html=True)
    c1, c2, c3 = st.columns(3)
    with c1:
        contract = st.selectbox("Contract", CATEGORICAL_OPTIONS["Contract"])
        paperless = st.selectbox("Paperless Billing", CATEGORICAL_OPTIONS["Paperless Billing"])
    with c2:
        payment_method = st.selectbox("Payment Method", CATEGORICAL_OPTIONS["Payment Method"])
        monthly_charges = st.number_input("Monthly Charges ($)", min_value=0.0, max_value=500.0, value=65.0, step=1.0)
    with c3:
        total_charges = st.number_input("Total Charges ($)", min_value=0.0, max_value=10000.0,
                                         value=float(monthly_charges * max(tenure, 1)), step=10.0,
                                         help="Cumulative amount billed to the customer so far.")

    return {
        "Gender": gender, "Senior Citizen": senior, "Partner": partner, "Dependents": dependents,
        "Tenure Months": tenure, "Phone Service": phone_service, "Multiple Lines": multiple_lines,
        "Internet Service": internet_service, "Online Security": online_security,
        "Online Backup": online_backup, "Device Protection": device_protection,
        "Tech Support": tech_support, "Streaming TV": streaming_tv, "Streaming Movies": streaming_movies,
        "Contract": contract, "Paperless Billing": paperless, "Payment Method": payment_method,
        "Monthly Charges": monthly_charges, "Total Charges": total_charges,
    }


def render(artifacts: ModelArtifacts) -> None:
    st.markdown(
        """
        <div class="tci-page-header">
            <h1>Customer Churn Prediction</h1>
            <p>Enter customer information to estimate churn probability.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.write("")

    raw = _collect_inputs()

    st.markdown("<div class='tci-divider'></div>", unsafe_allow_html=True)
    c1, c2 = st.columns([2, 1])
    with c1:
        model_choice = st.selectbox(
            "Prediction Model", ["Model Consensus", "Logistic Regression", "Naive Bayes", "KNN"],
            help="Model Consensus averages all three models and is a project-level heuristic, not a separately trained ensemble.",
        )
    with c2:
        st.write("")
        st.write("")
        predict_clicked = st.button("Predict Churn Risk", use_container_width=True)

    if predict_clicked:
        errors = validate_inputs(raw)
        if errors:
            for e in errors:
                st.error(e)
            return

        with st.spinner("Running prediction..."):
            try:
                result = build_prediction_result(raw, artifacts, selected_model=model_choice)
            except Exception as e:
                st.error(f"Prediction failed: {e}")
                return

        risk_factors, protective_factors = identify_risk_factors(raw)
        recommendations = generate_recommendations(raw, risk_factors)

        # Persist for the Customer Risk Profile page
        st.session_state["last_prediction_raw"] = raw
        st.session_state["last_prediction_result"] = result
        st.session_state["last_risk_factors"] = risk_factors
        st.session_state["last_protective_factors"] = protective_factors
        st.session_state["last_recommendations"] = recommendations

        st.success("Prediction complete.")
        st.markdown("<div class='tci-divider'></div>", unsafe_allow_html=True)

        # ---- Result card ----
        headline = "Customer is likely to churn" if result.predicted_class == 1 else "Customer is likely to stay"
        col1, col2 = st.columns([1.1, 1])
        with col1:
            risk_card(result.risk_level, headline, result.display_probability)
            st.markdown(
                f"""
                <div class="tci-card" style="margin-top:14px;">
                    <div style="display:flex; justify-content:space-between; flex-wrap:wrap; gap:14px;">
                        <div>
                            <div class="tci-kpi-label">Churn Probability</div>
                            <div class="tci-kpi-value">{result.display_probability*100:.1f}%</div>
                        </div>
                        <div>
                            <div class="tci-kpi-label">Predicted Class</div>
                            <div class="tci-kpi-value" style="font-size:20px;">{"Churn" if result.predicted_class else "No Churn"}</div>
                        </div>
                        <div>
                            <div class="tci-kpi-label">Model Used</div>
                            <div class="tci-kpi-value" style="font-size:20px;">{result.selected_model}</div>
                        </div>
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )
        with col2:
            st.plotly_chart(probability_gauge(result.display_probability), use_container_width=True)

        # ---- Multi-model comparison ----
        st.markdown("<div class='tci-divider'></div>", unsafe_allow_html=True)
        section_title("Model Predictions", "Each model runs independently on the same customer input")

        mcols = st.columns(len(result.per_model))
        for col, p in zip(mcols, result.per_model):
            with col:
                st.markdown(
                    f"""
                    <div class="tci-kpi-card">
                        <div class="tci-kpi-label">{p.model_name}</div>
                        <div class="tci-kpi-value">{p.probability*100:.1f}%</div>
                        <div class="tci-kpi-delta" style="color:{'#DC2626' if p.predicted_class else '#16A34A'}">
                            {"Churn" if p.predicted_class else "No Churn"}
                        </div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )

        fig = go.Figure(go.Bar(
            x=[p.model_name for p in result.per_model],
            y=[p.probability * 100 for p in result.per_model],
            marker_color=[COLORS["primary"], COLORS["secondary"], COLORS["accent"]],
            text=[f"{p.probability*100:.1f}%" for p in result.per_model],
            textposition="outside",
        ))
        fig.update_layout(height=300, margin=dict(l=10, r=10, t=20, b=10),
                           yaxis_title="Churn Probability (%)", yaxis_range=[0, 100],
                           paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                           font={"family": "Inter"})
        st.plotly_chart(fig, use_container_width=True)

        st.markdown(
            f"""
            <div class="tci-card">
                <div class="tci-section-title" style="margin-top:0;">Model Consensus</div>
                <p style="color:#334155; font-size:14.5px;">
                    <b>{result.consensus_votes_churn} out of {result.consensus_total}</b> models predict
                    <b>{"CHURN" if result.consensus_votes_churn > result.consensus_total/2 else "NO CHURN"}</b>.
                    Average probability across models: <b>{result.consensus_probability*100:.1f}%</b>.
                </p>
                <p class="tci-footnote">Model Consensus is a project-level heuristic (majority vote + average
                probability across the three independently trained models) — not a separately trained ensemble model.</p>
            </div>
            """,
            unsafe_allow_html=True,
        )

        # ---- Download report ----
        st.markdown("<div class='tci-divider'></div>", unsafe_allow_html=True)
        section_title("Download Prediction Report")
        dcol1, dcol2, dcol3 = st.columns(3)
        csv_bytes = build_csv_report(raw, result, risk_factors, protective_factors, recommendations)
        txt_bytes = build_txt_report(raw, result, risk_factors, protective_factors, recommendations)
        pdf_bytes = build_pdf_report(raw, result, risk_factors, protective_factors, recommendations)
        with dcol1:
            st.download_button("Download CSV Report", csv_bytes, file_name="churn_prediction_report.csv",
                                mime="text/csv", use_container_width=True)
        with dcol2:
            st.download_button("Download TXT Report", txt_bytes, file_name="churn_prediction_report.txt",
                                mime="text/plain", use_container_width=True)
        with dcol3:
            if pdf_bytes:
                st.download_button("Download PDF Report", pdf_bytes, file_name="churn_prediction_report.pdf",
                                    mime="application/pdf", use_container_width=True)
            else:
                st.caption("PDF export requires the `reportlab` package (see requirements.txt).")

        st.info("View the full breakdown — risk factors, protective factors, and retention actions — on the "
                "**Customer Risk Profile** page.")
    else:
        st.caption("Fill in the customer details above and click **Predict Churn Risk** to run the models.")
