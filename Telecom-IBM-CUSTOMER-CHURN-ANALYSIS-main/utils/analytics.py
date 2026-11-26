"""
analytics.py
============
Dataset loading + KPI/insight calculations for the Executive Dashboard and
Churn Analytics pages, plus live (not hardcoded) model evaluation for the
Model Performance page — metrics are computed by re-running the saved
scaler/models against a reproducible train/test split of the actual dataset.
"""

from __future__ import annotations

import os

import numpy as np
import pandas as pd
import streamlit as st
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
    roc_auc_score,
)
from sklearn.model_selection import train_test_split

from utils.model_loader import ModelArtifacts
from utils.preprocessing import build_train_matrix, clean_and_engineer

DATA_PATH = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data", "Telco_customer_churn.xlsx"
)


@st.cache_data(show_spinner="Loading dataset...")
def load_dataset() -> pd.DataFrame:
    if not os.path.exists(DATA_PATH):
        raise FileNotFoundError(
            f"Dataset not found at {DATA_PATH}. Please place Telco_customer_churn.xlsx inside the data/ folder."
        )
    df = pd.read_excel(DATA_PATH)
    return clean_and_engineer(df)


def compute_kpis(df: pd.DataFrame) -> dict[str, float]:
    total_customers = len(df)
    churned = int((df["Churn Label"] == "Yes").sum())
    active = total_customers - churned
    churn_rate = (churned / total_customers * 100) if total_customers else 0.0
    avg_monthly = float(df["Monthly Charges"].mean()) if total_customers else 0.0
    avg_tenure = float(df["Tenure Months"].mean()) if total_customers else 0.0
    return {
        "total_customers": total_customers,
        "churn_rate": churn_rate,
        "active_customers": active,
        "churned_customers": churned,
        "avg_monthly_charges": avg_monthly,
        "avg_tenure": avg_tenure,
    }


def generate_key_insights(df: pd.DataFrame) -> list[str]:
    """Insights are calculated from the dataset, never hardcoded."""
    insights = []
    if df.empty:
        return ["Not enough data to generate insights."]

    overall_rate = (df["Churn Label"] == "Yes").mean() * 100

    if "Contract" in df.columns:
        by_contract = df.groupby("Contract")["Churn Label"].apply(lambda s: (s == "Yes").mean() * 100)
        if "Month-to-month" in by_contract.index:
            mtm_rate = by_contract["Month-to-month"]
            if mtm_rate > overall_rate:
                insights.append(
                    f"Month-to-month contract customers churn at {mtm_rate:.1f}%, "
                    f"compared to the overall rate of {overall_rate:.1f}%."
                )
        long_term = [c for c in ["One year", "Two year"] if c in by_contract.index]
        if long_term:
            lt_rate = by_contract[long_term].mean()
            if lt_rate < overall_rate:
                insights.append(
                    f"Long-term contracts (one/two year) show a lower churn rate of {lt_rate:.1f}% "
                    f"on average, versus {overall_rate:.1f}% overall."
                )

    if "Tenure Months" in df.columns:
        churn_tenure = df.loc[df["Churn Label"] == "Yes", "Tenure Months"].mean()
        stay_tenure = df.loc[df["Churn Label"] == "No", "Tenure Months"].mean()
        if pd.notna(churn_tenure) and pd.notna(stay_tenure) and churn_tenure < stay_tenure:
            insights.append(
                f"Customers who churned had an average tenure of {churn_tenure:.1f} months, "
                f"versus {stay_tenure:.1f} months for retained customers — shorter tenure is "
                f"associated with higher churn risk."
            )

    if "Monthly Charges" in df.columns:
        churn_charges = df.loc[df["Churn Label"] == "Yes", "Monthly Charges"].mean()
        stay_charges = df.loc[df["Churn Label"] == "No", "Monthly Charges"].mean()
        if pd.notna(churn_charges) and pd.notna(stay_charges) and churn_charges > stay_charges:
            insights.append(
                f"Churned customers pay ${churn_charges:.2f}/month on average, versus "
                f"${stay_charges:.2f}/month for retained customers — higher monthly charges "
                f"may be associated with increased churn."
            )

    if "Internet Service" in df.columns:
        by_internet = df.groupby("Internet Service")["Churn Label"].apply(lambda s: (s == "Yes").mean() * 100)
        if "Fiber optic" in by_internet.index and by_internet["Fiber optic"] > overall_rate:
            insights.append(
                f"Fiber optic internet customers churn at {by_internet['Fiber optic']:.1f}%, "
                f"the highest among internet service types."
            )

    if "Tech Support" in df.columns:
        by_support = df.groupby("Tech Support")["Churn Label"].apply(lambda s: (s == "Yes").mean() * 100)
        if "No" in by_support.index and "Yes" in by_support.index and by_support["No"] > by_support["Yes"]:
            insights.append(
                f"Customers without tech support churn at {by_support['No']:.1f}%, compared to "
                f"{by_support['Yes']:.1f}% for those with tech support."
            )

    if not insights:
        insights.append("No strong patterns detected in the current filtered data.")

    return insights


def filter_dataset(df: pd.DataFrame, filters: dict[str, str]) -> pd.DataFrame:
    filtered = df.copy()
    for col, value in filters.items():
        if value and value != "All" and col in filtered.columns:
            filtered = filtered[filtered[col] == value]
    return filtered


def churn_rate_by(df: pd.DataFrame, column: str) -> pd.DataFrame:
    if column not in df.columns or df.empty:
        return pd.DataFrame(columns=[column, "Churn Rate (%)", "Customers"])
    grouped = df.groupby(column, observed=True).agg(
        Customers=("Churn Label", "size"),
        Churned=("Churn Label", lambda s: (s == "Yes").sum()),
    )
    grouped["Churn Rate (%)"] = (grouped["Churned"] / grouped["Customers"] * 100).round(1)
    grouped = grouped.reset_index()
    return grouped[[column, "Churn Rate (%)", "Customers"]]


# ---------------------------------------------------------------------------
# Live model evaluation (Model Performance page) — nothing here is hardcoded.
# ---------------------------------------------------------------------------
@st.cache_data(show_spinner="Evaluating models on the test split...")
def evaluate_models(_artifacts: ModelArtifacts, _df_raw_hash: str) -> dict:
    """Reproduces the exact train/test split used in training (random_state=42,
    stratified) and evaluates the already-trained models on the held-out test
    set. Metrics are always computed live from the dataset + models — never
    stored constants.
    """
    df_raw = pd.read_excel(DATA_PATH)
    artifacts = _artifacts

    X_encoded, y = build_train_matrix(df_raw, artifacts.numeric_features, artifacts.categorical_features)

    # Align columns to the training-time encoded column space (handles any
    # rare category present/absent between runs).
    X_encoded = X_encoded.reindex(columns=artifacts.encoded_columns, fill_value=0)

    X_train, X_test, y_train, y_test = train_test_split(
        X_encoded, y, test_size=0.20, random_state=42, stratify=y
    )

    numeric_cols = [c for c in artifacts.numeric_features if c in X_test.columns]
    X_test_scaled = X_test.copy()
    X_test_scaled[numeric_cols] = artifacts.scaler.transform(X_test[numeric_cols])
    X_test_selected = X_test_scaled[artifacts.selected_features]

    results = {}
    for name, model in artifacts.models.items():
        y_pred = model.predict(X_test_selected)
        y_prob = model.predict_proba(X_test_selected)[:, 1]
        results[name] = {
            "accuracy": accuracy_score(y_test, y_pred),
            "precision": precision_score(y_test, y_pred, zero_division=0),
            "recall": recall_score(y_test, y_pred, zero_division=0),
            "f1": f1_score(y_test, y_pred, zero_division=0),
            "roc_auc": roc_auc_score(y_test, y_prob),
            "confusion_matrix": confusion_matrix(y_test, y_pred).tolist(),
            "classification_report": classification_report(
                y_test, y_pred, target_names=["No Churn", "Churn"], output_dict=True, zero_division=0
            ),
        }
    return results


def best_model_by_f1(results: dict) -> str:
    return max(results.items(), key=lambda kv: kv[1]["f1"])[0]
