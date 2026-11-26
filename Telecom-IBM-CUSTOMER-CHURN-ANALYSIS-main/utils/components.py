"""
components.py
=============
Reusable rendering helpers: KPI cards, gauges, radar charts, confusion-matrix
heatmaps. Keeps app.py focused on page composition rather than chart plumbing.
"""

from __future__ import annotations

import plotly.graph_objects as go
import streamlit as st

from utils.constants import COLORS


def kpi_card(label: str, value: str, icon: str = "", delta: str | None = None,
             delta_color: str = "#16A34A", icon_bg: str = "rgba(79,70,229,0.1)",
             icon_color: str = "#4F46E5") -> None:
    delta_html = f'<div class="tci-kpi-delta" style="color:{delta_color}">{delta}</div>' if delta else ""
    st.markdown(
        f"""
        <div class="tci-kpi-card">
            <div style="display:flex; justify-content:space-between; align-items:flex-start;">
                <div class="tci-kpi-label">{label}</div>
                <div class="tci-kpi-icon" style="background:{icon_bg}; color:{icon_color};">{icon}</div>
            </div>
            <div class="tci-kpi-value">{value}</div>
            {delta_html}
        </div>
        """,
        unsafe_allow_html=True,
    )


def section_title(title: str, subtitle: str | None = None) -> None:
    sub_html = f'<div class="tci-section-sub">{subtitle}</div>' if subtitle else ""
    st.markdown(f'<div class="tci-section-title">{title}</div>{sub_html}', unsafe_allow_html=True)


def risk_card(risk_level: str, headline: str, probability: float) -> None:
    css_class = {"HIGH": "tci-risk-high", "MEDIUM": "tci-risk-medium", "LOW": "tci-risk-low"}[risk_level]
    label = {"HIGH": "HIGH CHURN RISK", "MEDIUM": "MEDIUM CHURN RISK", "LOW": "LOW CHURN RISK"}[risk_level]
    st.markdown(
        f"""
        <div class="tci-risk-card {css_class}">
            <h2>{label}</h2>
            <p>{headline}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def probability_gauge(probability: float, title: str = "Churn Probability") -> go.Figure:
    pct = probability * 100
    if pct < 30:
        bar_color = COLORS["success"]
    elif pct < 60:
        bar_color = COLORS["warning"]
    else:
        bar_color = COLORS["danger"]

    fig = go.Figure(
        go.Indicator(
            mode="gauge+number",
            value=pct,
            number={"suffix": "%", "font": {"size": 36, "color": "#0F172A"}},
            title={"text": title, "font": {"size": 14, "color": "#64748B"}},
            gauge={
                "axis": {"range": [0, 100], "tickwidth": 1, "tickcolor": "#94A3B8"},
                "bar": {"color": bar_color, "thickness": 0.28},
                "bgcolor": "white",
                "borderwidth": 0,
                "steps": [
                    {"range": [0, 30], "color": "rgba(22,163,74,0.12)"},
                    {"range": [30, 60], "color": "rgba(217,119,6,0.12)"},
                    {"range": [60, 100], "color": "rgba(220,38,38,0.12)"},
                ],
            },
        )
    )
    fig.update_layout(height=260, margin=dict(l=20, r=20, t=50, b=10),
                       paper_bgcolor="rgba(0,0,0,0)", font={"family": "Inter"})
    return fig


def radar_chart(metrics_by_model: dict[str, dict[str, float]]) -> go.Figure:
    categories = ["Accuracy", "Precision", "Recall", "F1", "ROC-AUC"]
    keys = ["accuracy", "precision", "recall", "f1", "roc_auc"]
    palette = [COLORS["primary"], COLORS["secondary"], COLORS["accent"]]

    fig = go.Figure()
    for i, (model_name, m) in enumerate(metrics_by_model.items()):
        values = [m[k] for k in keys]
        values.append(values[0])
        cats = categories + [categories[0]]
        fig.add_trace(go.Scatterpolar(
            r=values, theta=cats, fill="toself", name=model_name,
            line=dict(color=palette[i % len(palette)]),
            opacity=0.75,
        ))
    fig.update_layout(
        polar=dict(radialaxis=dict(visible=True, range=[0, 1])),
        showlegend=True, height=420,
        margin=dict(l=40, r=40, t=30, b=30),
        paper_bgcolor="rgba(0,0,0,0)",
        font={"family": "Inter"},
        legend=dict(orientation="h", yanchor="bottom", y=-0.15),
    )
    return fig


def confusion_matrix_heatmap(cm: list[list[int]], model_name: str) -> go.Figure:
    labels = ["No Churn", "Churn"]
    z = cm
    annotations_text = [
        [f"TN: {z[0][0]}", f"FP: {z[0][1]}"],
        [f"FN: {z[1][0]}", f"TP: {z[1][1]}"],
    ]
    fig = go.Figure(data=go.Heatmap(
        z=z, x=labels, y=labels,
        colorscale=[[0, "#EEF2FF"], [1, COLORS["primary"]]],
        showscale=False,
        text=annotations_text, texttemplate="%{text}",
        textfont={"size": 13, "color": "#0F172A"},
    ))
    fig.update_layout(
        title=f"{model_name}", xaxis_title="Predicted", yaxis_title="Actual",
        height=320, margin=dict(l=10, r=10, t=40, b=10),
        paper_bgcolor="rgba(0,0,0,0)", font={"family": "Inter", "size": 12},
        yaxis=dict(autorange="reversed"),
    )
    return fig


def empty_state(message: str, icon: str = "") -> None:
    st.markdown(
        f"""
        <div class="tci-card" style="text-align:center; padding:40px 20px; color:#64748B;">
            <div style="font-size:28px; margin-bottom:8px;">{icon}</div>
            <div style="font-size:14px;">{message}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )
