"""
constants.py
============
Central schema definitions that mirror the exact preprocessing pipeline used
in `churn_analysis.ipynb`. Keeping these in one place guarantees the Streamlit
UI reproduces the same cleaning, feature engineering, and encoding logic that
was used to train the models saved in `churn_models/`.
"""

from __future__ import annotations

# ---------------------------------------------------------------------------
# Brand / visual identity
# ---------------------------------------------------------------------------
COLORS = {
    "primary": "#4F46E5",
    "secondary": "#7C3AED",
    "accent": "#06B6D4",
    "bg_light": "#F8FAFC",
    "bg_dark": "#0F172A",
    "success": "#16A34A",
    "warning": "#D97706",
    "danger": "#DC2626",
}

RISK_THRESHOLDS = {
    "low": 0.30,   # 0 - 30%  -> LOW
    "medium": 0.60,  # 30 - 60% -> MEDIUM, above -> HIGH
}

# ---------------------------------------------------------------------------
# Raw columns dropped before modelling (identifiers / geography / leakage)
# ---------------------------------------------------------------------------
COLUMNS_TO_DROP = [
    "CustomerID", "Count", "Country", "State", "City", "Zip Code",
    "Lat Long", "Churn Value", "Churn Score", "Churn Reason",
]

# Numeric columns that exist in the training matrix but are NOT collected
# from the user (geography / business score). We fall back to the dataset
# mean for these so the saved StandardScaler still receives every column it
# was fitted on, in the exact same order.
GEO_DEFAULT_NUMERIC = ["Latitude", "Longitude", "CLTV"]

# Service columns used to engineer "Total Services"
SERVICE_COLUMNS = [
    "Online Security", "Online Backup", "Device Protection",
    "Tech Support", "Streaming TV", "Streaming Movies",
]

# Human-readable dropdown options (raw values as they appear in the dataset)
CATEGORICAL_OPTIONS = {
    "Gender": ["Female", "Male"],
    "Senior Citizen": ["No", "Yes"],
    "Partner": ["No", "Yes"],
    "Dependents": ["No", "Yes"],
    "Phone Service": ["No", "Yes"],
    "Multiple Lines": ["No", "No phone service", "Yes"],
    "Internet Service": ["DSL", "Fiber optic", "No"],
    "Online Security": ["No", "No internet service", "Yes"],
    "Online Backup": ["No", "No internet service", "Yes"],
    "Device Protection": ["No", "No internet service", "Yes"],
    "Tech Support": ["No", "No internet service", "Yes"],
    "Streaming TV": ["No", "No internet service", "Yes"],
    "Streaming Movies": ["No", "No internet service", "Yes"],
    "Contract": ["Month-to-month", "One year", "Two year"],
    "Paperless Billing": ["No", "Yes"],
    "Payment Method": [
        "Bank transfer (automatic)", "Credit card (automatic)",
        "Electronic check", "Mailed check",
    ],
}

# Baseline (dropped-first) category per feature under pd.get_dummies(drop_first=True)
BASELINE_CATEGORY = {col: opts[0] for col, opts in CATEGORICAL_OPTIONS.items()}
# 'Tenure Group' is engineered, not asked directly, but follows the same rule
TENURE_GROUP_OPTIONS = ["0-1 Year", "1-2 Years", "2-4 Years", "4+ Years"]
BASELINE_CATEGORY["Tenure Group"] = TENURE_GROUP_OPTIONS[0]

# Services-that-require-internet -> forced value when a customer has no internet
NO_INTERNET_DEPENDENT_COLS = [
    "Online Security", "Online Backup", "Device Protection",
    "Tech Support", "Streaming TV", "Streaming Movies",
]

# Friendly labels for the model package keys
MODEL_LABELS = {
    "logistic_model": "Logistic Regression",
    "naive_bayes": "Naive Bayes",
    "knn_model": "KNN",
}

FORM_TO_RAW_COLUMN = {
    # Customer profile
    "gender": "Gender",
    "senior_citizen": "Senior Citizen",
    "partner": "Partner",
    "dependents": "Dependents",
    "tenure_months": "Tenure Months",
    # Services
    "phone_service": "Phone Service",
    "multiple_lines": "Multiple Lines",
    "internet_service": "Internet Service",
    "online_security": "Online Security",
    "online_backup": "Online Backup",
    "device_protection": "Device Protection",
    "tech_support": "Tech Support",
    "streaming_tv": "Streaming TV",
    "streaming_movies": "Streaming Movies",
    # Billing
    "contract": "Contract",
    "paperless_billing": "Paperless Billing",
    "payment_method": "Payment Method",
    "monthly_charges": "Monthly Charges",
    "total_charges": "Total Charges",
}
