"""Executive Dashboard — landing page with KPIs, charts, and auto-generated insights."""

from __future__ import annotations

import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from utils.analytics import compute_kpis, generate_key_insights, load_dataset
from utils.components import kpi_card, section_title
from utils.constants import COLORS


def render() -> None:
    st.markdown(
        """
        <div class="tci-hero">
            <h1>Telco Customer Churn Intelligence</h1>
            <p>AI-powered customer retention and churn risk analytics</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    try:
        df = load_dataset()
    except FileNotFoundError as e:
        st.error(str(e))
        return

    kpis = compute_kpis(df)

    c1, c2, c3, c4, c5, c6 = st.columns(6)
    with c1:
        kpi_card("Total Customers", f"{kpis['total_customers']:,}", "\U0001F465")
    with c2:
        kpi_card("Overall Churn Rate", f"{kpis['churn_rate']:.1f}%", "\U0001F4C9",
                  icon_bg="rgba(220,38,38,0.1)", icon_color=COLORS["danger"])
    with c3:
        kpi_card("Active Customers", f"{kpis['active_customers']:,}", "\u2705",
                  icon_bg="rgba(22,163,74,0.1)", icon_color=COLORS["success"])
    with c4:
        kpi_card("Churned Customers", f"{kpis['churned_customers']:,}", "\u26A0\uFE0F",
                  icon_bg="rgba(217,119,6,0.1)", icon_color=COLORS["warning"])
    with c5:
        kpi_card("Avg Monthly Charges", f"${kpis['avg_monthly_charges']:.2f}", "\U0001F4B3")
    with c6:
        kpi_card("Avg Tenure", f"{kpis['avg_tenure']:.1f} mo", "\u23F1\uFE0F")

    st.markdown("<div class='tci-divider'></div>", unsafe_allow_html=True)

    col1, col2 = st.columns([1, 1.4])
    with col1:
        section_title("Customer Churn Distribution")
        churn_counts = df["Churn Label"].value_counts().rename({"Yes": "Churned", "No": "Retained"})
        fig = go.Figure(data=[go.Pie(
            labels=churn_counts.index, values=churn_counts.values, hole=0.62,
            marker=dict(colors=[COLORS["danger"], COLORS["primary"]]),
            textinfo="percent+label",
        )])
        fig.update_layout(height=340, margin=dict(l=10, r=10, t=10, b=10),
                           showlegend=True, paper_bgcolor="rgba(0,0,0,0)",
                           font={"family": "Inter"})
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        section_title("Churn by Contract Type")
        contract_churn = (
            df.groupby(["Contract", "Churn Label"]).size().reset_index(name="Customers")
        )
        fig2 = px.bar(
            contract_churn, x="Contract", y="Customers", color="Churn Label",
            barmode="group", color_discrete_map={"Yes": COLORS["danger"], "No": COLORS["primary"]},
        )
        fig2.update_layout(height=340, margin=dict(l=10, r=10, t=10, b=10),
                            paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                            font={"family": "Inter"}, legend_title_text="Churned")
        st.plotly_chart(fig2, use_container_width=True)

    col3, col4 = st.columns(2)
    with col3:
        section_title("Churn by Internet Service")
        net_churn = df.groupby(["Internet Service", "Churn Label"]).size().reset_index(name="Customers")
        fig3 = px.bar(
            net_churn, x="Internet Service", y="Customers", color="Churn Label",
            barmode="group", color_discrete_map={"Yes": COLORS["danger"], "No": COLORS["primary"]},
        )
        fig3.update_layout(height=320, margin=dict(l=10, r=10, t=10, b=10),
                            paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                            font={"family": "Inter"}, legend_title_text="Churned")
        st.plotly_chart(fig3, use_container_width=True)

    with col4:
        section_title("Monthly Charges vs Churn")
        fig4 = px.box(
            df, x="Churn Label", y="Monthly Charges", color="Churn Label",
            color_discrete_map={"Yes": COLORS["danger"], "No": COLORS["primary"]},
        )
        fig4.update_layout(height=320, margin=dict(l=10, r=10, t=10, b=10),
                            paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                            font={"family": "Inter"}, showlegend=False)
        st.plotly_chart(fig4, use_container_width=True)

    st.markdown("<div class='tci-divider'></div>", unsafe_allow_html=True)
    section_title("Key Insights", "Automatically calculated from the current dataset")
    insights = generate_key_insights(df)
    cols = st.columns(2)
    for i, insight in enumerate(insights):
        with cols[i % 2]:
            st.markdown(
                f"""<div class="tci-rec-item">\U0001F4A1 {insight}</div>""",
                unsafe_allow_html=True,
            )
