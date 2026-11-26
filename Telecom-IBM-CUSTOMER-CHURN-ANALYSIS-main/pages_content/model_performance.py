"""Model Performance — live-computed evaluation dashboard for all three models."""

from __future__ import annotations

import os

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from utils.analytics import DATA_PATH, best_model_by_f1, evaluate_models
from utils.components import confusion_matrix_heatmap, radar_chart, section_title
from utils.constants import COLORS
from utils.model_loader import ModelArtifacts


def render(artifacts: ModelArtifacts) -> None:
    st.markdown(
        """
        <div class="tci-page-header">
            <h1>Model Performance</h1>
            <p>Evaluation metrics computed live from the actual dataset and trained models.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.write("")

    if not os.path.exists(DATA_PATH):
        st.error(f"Dataset not found at {DATA_PATH}. Please place Telco_customer_churn.xlsx inside the data/ folder.")
        return

    df_hash = str(os.path.getmtime(DATA_PATH))
    with st.spinner("Evaluating models on a held-out test split..."):
        try:
            results = evaluate_models(artifacts, df_hash)
        except Exception as e:
            st.error(f"Could not evaluate models: {e}")
            return

    # ---- Metric cards per model ----
    for model_name, m in results.items():
        section_title(model_name)
        c1, c2, c3, c4, c5 = st.columns(5)
        for col, (label, key) in zip(
            (c1, c2, c3, c4, c5),
            [("Accuracy", "accuracy"), ("Precision", "precision"), ("Recall", "recall"),
             ("F1 Score", "f1"), ("ROC-AUC", "roc_auc")],
        ):
            with col:
                st.markdown(
                    f"""
                    <div class="tci-kpi-card">
                        <div class="tci-kpi-label">{label}</div>
                        <div class="tci-kpi-value">{m[key]*100:.1f}%</div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
        st.write("")

    st.markdown("<div class='tci-divider'></div>", unsafe_allow_html=True)

    col1, col2 = st.columns(2)
    with col1:
        section_title("Model Comparison")
        metrics_df = pd.DataFrame({
            name: {k: v for k, v in m.items() if k in ("accuracy", "precision", "recall", "f1", "roc_auc")}
            for name, m in results.items()
        }).T.reset_index().rename(columns={"index": "Model"})
        metrics_long = metrics_df.melt(id_vars="Model", var_name="Metric", value_name="Score")
        fig = go.Figure()
        palette = [COLORS["primary"], COLORS["secondary"], COLORS["accent"], "#F59E0B", "#EC4899"]
        for i, metric in enumerate(["accuracy", "precision", "recall", "f1", "roc_auc"]):
            sub = metrics_long[metrics_long["Metric"] == metric]
            fig.add_trace(go.Bar(name=metric.upper(), x=sub["Model"], y=sub["Score"],
                                  marker_color=palette[i % len(palette)]))
        fig.update_layout(barmode="group", height=380, yaxis_range=[0, 1],
                           margin=dict(l=10, r=10, t=20, b=10),
                           paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                           font={"family": "Inter"}, legend=dict(orientation="h", y=-0.15))
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        section_title("Metric Radar")
        st.plotly_chart(radar_chart(results), use_container_width=True)

    st.markdown("<div class='tci-divider'></div>", unsafe_allow_html=True)
    section_title("Confusion Matrices")
    cm_cols = st.columns(3)
    for col, (name, m) in zip(cm_cols, results.items()):
        with col:
            st.plotly_chart(confusion_matrix_heatmap(m["confusion_matrix"], name), use_container_width=True)

    with st.expander("View classification reports"):
        for name, m in results.items():
            st.markdown(f"**{name}**")
            report_df = pd.DataFrame(m["classification_report"]).T
            st.dataframe(report_df.style.format("{:.3f}"), use_container_width=True)

    st.markdown("<div class='tci-divider'></div>", unsafe_allow_html=True)
    best = best_model_by_f1(results)
    st.markdown(
        f"""
        <div class="tci-card">
            <div class="tci-section-title" style="margin-top:0;">Best Performing Model: {best}</div>
            <p style="color:#334155; font-size:14px; line-height:1.6;">
                F1-score was selected as the primary comparison metric because the dataset contains class
                imbalance and both precision and recall are important for a churn-prediction use case —
                missing an actual churner (low recall) and wasting retention budget on false positives
                (low precision) both carry real business cost.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    _render_explainability(artifacts)


def _render_explainability(artifacts: ModelArtifacts) -> None:
    st.markdown("<div class='tci-divider'></div>", unsafe_allow_html=True)
    section_title("Model Explainability", "Based on the trained Logistic Regression coefficients")

    logistic = artifacts.models.get("Logistic Regression")
    if logistic is None or not hasattr(logistic, "coef_"):
        st.caption("Logistic Regression model not available for coefficient-based explainability.")
        return

    coefs = pd.Series(logistic.coef_[0], index=artifacts.selected_features).sort_values()

    col1, col2 = st.columns(2)
    with col1:
        st.markdown("**Top Churn Drivers**")
        top_pos = coefs.tail(8).sort_values(ascending=False)
        fig = go.Figure(go.Bar(
            x=top_pos.values, y=top_pos.index, orientation="h",
            marker_color=COLORS["danger"],
        ))
        fig.update_layout(height=320, margin=dict(l=10, r=10, t=10, b=10),
                           paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                           font={"family": "Inter", "size": 11}, xaxis_title="Coefficient (log-odds)")
        st.plotly_chart(fig, use_container_width=True)
    with col2:
        st.markdown("**Top Retention Drivers**")
        top_neg = coefs.head(8)
        fig2 = go.Figure(go.Bar(
            x=top_neg.values, y=top_neg.index, orientation="h",
            marker_color=COLORS["success"],
        ))
        fig2.update_layout(height=320, margin=dict(l=10, r=10, t=10, b=10),
                            paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                            font={"family": "Inter", "size": 11}, xaxis_title="Coefficient (log-odds)")
        st.plotly_chart(fig2, use_container_width=True)

    st.caption(
        "These coefficients show features **associated with higher or lower predicted churn** in the "
        "Logistic Regression model. This reflects statistical association learned from historical data, "
        "not a causal claim — correlation does not equal causation. This is a linear-model coefficient "
        "view, not a SHAP explanation."
    )
