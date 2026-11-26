"""
preprocessing.py
=================
Reproduces — exactly — the data cleaning, feature engineering, and encoding
steps performed in `churn_analysis.ipynb`, so that both:

1. A single customer entered through the UI, and
2. The full Excel dataset (for analytics / live model evaluation)

...are transformed identically to how the training data was built. This is
what keeps the Streamlit app's predictions consistent with the saved
`.pkl` models instead of silently drifting from the training pipeline.
"""

from __future__ import annotations

from typing import Any

import numpy as np
import pandas as pd

from utils.constants import (
    BASELINE_CATEGORY,
    COLUMNS_TO_DROP,
    GEO_DEFAULT_NUMERIC,
    NO_INTERNET_DEPENDENT_COLS,
    SERVICE_COLUMNS,
    TENURE_GROUP_OPTIONS,
)


# ---------------------------------------------------------------------------
# Dataset-level cleaning + feature engineering (mirrors notebook cells 15-49)
# ---------------------------------------------------------------------------
def clean_and_engineer(df_raw: pd.DataFrame) -> pd.DataFrame:
    """Apply the same cleaning + feature engineering used during training."""
    df = df_raw.copy()
    df = df.drop_duplicates()

    df["Total Charges"] = pd.to_numeric(df["Total Charges"], errors="coerce")
    df["Total Charges"] = df["Total Charges"].fillna(0)

    df["Avg Monthly Spend"] = np.where(
        df["Tenure Months"] > 0,
        df["Total Charges"] / df["Tenure Months"],
        df["Monthly Charges"],
    )

    df["Tenure Group"] = pd.cut(
        df["Tenure Months"],
        bins=[-1, 12, 24, 48, 72],
        labels=TENURE_GROUP_OPTIONS,
    )

    df["Total Services"] = 0
    for col in SERVICE_COLUMNS:
        df["Total Services"] += df[col].isin(["Yes"]).astype(int)

    df["Has Internet"] = (df["Internet Service"] != "No").astype(int)
    df["Has Phone"] = (df["Phone Service"] == "Yes").astype(int)

    return df


def model_ready_frame(df_raw: pd.DataFrame) -> pd.DataFrame:
    """Clean + engineer + drop leakage/identifier columns -> df_model."""
    df = clean_and_engineer(df_raw)
    return df.drop(columns=COLUMNS_TO_DROP, errors="ignore")


def encode_features(X: pd.DataFrame, categorical_features: list[str]) -> pd.DataFrame:
    """Same one-hot encoding used in training: pd.get_dummies(drop_first=True)."""
    return pd.get_dummies(X, columns=categorical_features, drop_first=True, dtype=int)


def build_train_matrix(df_raw: pd.DataFrame, numeric_features: list[str],
                        categorical_features: list[str]) -> tuple[pd.DataFrame, pd.Series]:
    """Full replication of notebook steps up to (and including) one-hot encoding.

    Returns (X_encoded, y) ready for the saved scaler / train_test_split.
    """
    df_model = model_ready_frame(df_raw)
    X = df_model.drop(columns=["Churn Label"])
    y = df_model["Churn Label"].map({"No": 0, "Yes": 1})
    X_encoded = encode_features(X, categorical_features)
    return X_encoded, y


# ---------------------------------------------------------------------------
# Single-customer transform (used by the Prediction / What-If pages)
# ---------------------------------------------------------------------------
def _apply_dependency_rules(raw: dict[str, Any]) -> dict[str, Any]:
    """Force logically-dependent categorical fields to their only valid value,
    matching how the raw dataset itself is structured (e.g. a customer with
    no internet service cannot have "Online Security = Yes")."""
    raw = dict(raw)
    if raw.get("Internet Service") == "No":
        for col in NO_INTERNET_DEPENDENT_COLS:
            raw[col] = "No internet service"
    if raw.get("Phone Service") == "No":
        raw["Multiple Lines"] = "No phone service"
    return raw


def engineer_single_record(raw: dict[str, Any]) -> dict[str, Any]:
    """Compute the 5 engineered features for one customer record."""
    raw = _apply_dependency_rules(raw)

    tenure = float(raw["Tenure Months"])
    monthly = float(raw["Monthly Charges"])
    total = float(raw["Total Charges"])

    avg_monthly_spend = (total / tenure) if tenure > 0 else monthly

    if tenure <= 12:
        tenure_group = "0-1 Year"
    elif tenure <= 24:
        tenure_group = "1-2 Years"
    elif tenure <= 48:
        tenure_group = "2-4 Years"
    else:
        tenure_group = "4+ Years"

    total_services = sum(1 for col in SERVICE_COLUMNS if raw.get(col) == "Yes")
    has_internet = int(raw["Internet Service"] != "No")
    has_phone = int(raw["Phone Service"] == "Yes")

    engineered = dict(raw)
    engineered["Avg Monthly Spend"] = avg_monthly_spend
    engineered["Tenure Group"] = tenure_group
    engineered["Total Services"] = total_services
    engineered["Has Internet"] = has_internet
    engineered["Has Phone"] = has_phone
    return engineered


def transform_single_input(
    raw: dict[str, Any],
    scaler,
    numeric_features: list[str],
    encoded_columns: list[str],
    selected_features: list[str],
    geo_defaults: dict[str, float] | None = None,
) -> pd.DataFrame:
    """Turn one human-readable customer record into the exact feature vector
    (same columns, same order, same scaling) the saved models expect.

    Steps: engineer features -> one-hot encode to the training's column
    space -> scale numeric columns with the SAVED scaler -> select the
    saved top-N features in the saved order.
    """
    geo_defaults = geo_defaults or {}
    engineered = engineer_single_record(raw)

    # Fill in numeric columns the UI doesn't collect (geography / CLTV) with
    # dataset-mean defaults so the saved scaler receives a complete row.
    for col in GEO_DEFAULT_NUMERIC:
        if col not in engineered:
            engineered[col] = geo_defaults.get(col, 0.0)

    # Start every encoded column at 0
    row = {col: 0 for col in encoded_columns}

    # Fill numeric columns directly
    for col in numeric_features:
        if col in engineered:
            row[col] = float(engineered[col])

    # Fill one-hot dummies: encoded columns look like "Feature_Value"
    for feature, baseline in BASELINE_CATEGORY.items():
        value = engineered.get(feature)
        if value is None or value == baseline:
            continue  # baseline category -> all dummies stay 0
        dummy_col = f"{feature}_{value}"
        if dummy_col in row:
            row[dummy_col] = 1

    X_row = pd.DataFrame([row], columns=encoded_columns)

    # Scale numeric columns with the SAME fitted scaler used in training
    numeric_cols_present = [c for c in numeric_features if c in X_row.columns]
    X_scaled = X_row.copy()
    X_scaled[numeric_cols_present] = scaler.transform(X_row[numeric_cols_present])

    return X_scaled[selected_features]


def validate_inputs(raw: dict[str, Any]) -> list[str]:
    """Basic input validation. Returns a list of human-readable error strings."""
    errors = []
    if raw.get("Tenure Months", 0) < 0:
        errors.append("Tenure cannot be negative.")
    if raw.get("Monthly Charges", 0) < 0:
        errors.append("Monthly Charges cannot be negative.")
    if raw.get("Total Charges", 0) < 0:
        errors.append("Total Charges cannot be negative.")
    return errors
