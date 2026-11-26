"""Churn Analytics — interactive, filterable analytics over the raw dataset."""

from __future__ import annotations

import plotly.express as px
import streamlit as st

from utils.analytics import churn_rate_by, compute_kpis, filter_dataset, load_dataset
from utils.components import empty_state, kpi_card, section_title
from utils.constants import COLORS


FILTER_COLUMNS = [
    "Gender", "Contract", "Internet Service", "Payment Method",
    "Senior Citizen", "Partner", "Dependents",
]

CHART_SPECS = [
    ("Churn by Contract", "Contract"),
    ("Churn by Internet Service", "Internet Service"),
    ("Churn by Payment Method", "Payment Method"),
    ("Churn by Tenure Group", "Tenure Group"),
    ("Churn by Senior Citizen", "Senior Citizen"),
    ("Churn by Tech Support", "Tech Support"),
    ("Churn by Online Security", "Online Security"),
]


def render() -> None:
    st.markdown(
        """
        <div class="tci-page-header">
            <h1>Churn Analytics</h1>
            <p>Explore churn patterns across the customer base with live filters.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.write("")

    try:
        df = load_dataset()
    except FileNotFoundError as e:
        st.error(str(e))
        return

    with st.expander("Filters", expanded=True):
        filters = {}
        cols = st.columns(4)
        for i, col_name in enumerate(FILTER_COLUMNS):
            options = ["All"] + sorted(df[col_name].dropna().unique().tolist())
            with cols[i % 4]:
                filters[col_name] = st.selectbox(col_name, options, key=f"filter_{col_name}")

    filtered = filter_dataset(df, filters)

    if filtered.empty:
        empty_state("No customers match the selected filters. Try widening your filter selection.", icon="\U0001F50D")
        return

    kpis = compute_kpis(filtered)
    c1, c2, c3, c4 = st.columns(4)
    with c1:
        kpi_card("Customers", f"{kpis['total_customers']:,}", "\U0001F465")
    with c2:
        kpi_card("Churn Rate", f"{kpis['churn_rate']:.1f}%", "\U0001F4C9",
                  icon_bg="rgba(220,38,38,0.1)", icon_color=COLORS["danger"])
    with c3:
        kpi_card("Avg Charges", f"${kpis['avg_monthly_charges']:.2f}", "\U0001F4B3")
    with c4:
        kpi_card("Avg Tenure", f"{kpis['avg_tenure']:.1f} mo", "\u23F1\uFE0F")

    st.markdown("<div class='tci-divider'></div>", unsafe_allow_html=True)

    # Churn by Monthly Charges (distribution) + the 7 categorical breakdowns = 8 charts total
    section_title("Churn by Monthly Charges")
    fig_mc = px.histogram(
        filtered, x="Monthly Charges", color="Churn Label", barmode="overlay", nbins=30,
        color_discrete_map={"Yes": COLORS["danger"], "No": COLORS["primary"]},
    )
    fig_mc.update_layout(height=300, margin=dict(l=10, r=10, t=10, b=10),
                          paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                          font={"family": "Inter"}, legend_title_text="Churned")
    st.plotly_chart(fig_mc, use_container_width=True)

    grid = st.columns(2)
    for i, (title, col_name) in enumerate(CHART_SPECS):
        with grid[i % 2]:
            section_title(title)
            rate_df = churn_rate_by(filtered, col_name)
            if rate_df.empty:
                st.caption("No data available for this breakdown.")
                continue
            fig = px.bar(
                rate_df, x=col_name, y="Churn Rate (%)", color="Churn Rate (%)",
                color_continuous_scale=[COLORS["primary"], COLORS["danger"]],
                hover_data=["Customers"],
            )
            fig.update_layout(height=300, margin=dict(l=10, r=10, t=10, b=10),
                               paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                               font={"family": "Inter"}, coloraxis_showscale=False)
            st.plotly_chart(fig, use_container_width=True)

    st.markdown("<div class='tci-divider'></div>", unsafe_allow_html=True)
    with st.expander("Explore Dataset"):
        c1, c2, c3 = st.columns(3)
        with c1:
            st.metric("Rows", f"{filtered.shape[0]:,}")
        with c2:
            st.metric("Columns", f"{filtered.shape[1]:,}")
        with c3:
            st.metric("Missing Values", f"{int(filtered.isnull().sum().sum()):,}")

        dtype_df = filtered.dtypes.astype(str).reset_index()
        dtype_df.columns = ["Column", "Data Type"]
        st.dataframe(dtype_df, use_container_width=True, height=220)

        st.markdown("**Dataset Preview**")
        st.dataframe(filtered.head(50), use_container_width=True)

        csv_bytes = filtered.to_csv(index=False).encode("utf-8")
        st.download_button("Download Filtered Dataset (CSV)", csv_bytes,
                            file_name="filtered_telco_churn.csv", mime="text/csv")
