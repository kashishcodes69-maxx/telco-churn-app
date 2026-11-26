# Telco Customer Churn Intelligence Platform

An end-to-end IBM Telco Customer Churn analytics and prediction dashboard built with Streamlit. The app loads pre-trained models — it never retrains anything at runtime — and reproduces the exact preprocessing pipeline from `churn_analysis.ipynb` so that predictions stay consistent with how the models were trained.

## Overview

- Executive dashboard with KPIs, charts, and auto-generated insights
- Multi-model churn prediction (Logistic Regression, Naive Bayes, KNN) with a consensus heuristic
- Per-customer risk profile with rule-based risk/protective factors and retention recommendations
- Live-computed model performance dashboard (accuracy, precision, recall, F1, ROC-AUC, confusion matrices, radar chart)
- Coefficient-based explainability for Logistic Regression (top churn/retention drivers)
- Filterable churn analytics over the raw dataset
- Interactive what-if simulator (before/after churn probability)
- Downloadable prediction reports (CSV, TXT, PDF)

## Features

| Page | Description |
|---|---|
| Executive Dashboard | KPI cards, churn distribution, contract/internet breakdowns, monthly charges boxplot, auto-generated insights |
| Churn Prediction | Human-readable multi-column form → runs all 3 models → risk card, gauge, model comparison, consensus, downloadable report |
| Customer Risk Profile | Risk/protective factors and conditional retention recommendations for the last prediction |
| Model Performance | Live metric cards, comparison bar chart, radar chart, confusion matrices, classification reports, best-model selection, explainability |
| Churn Analytics | Filterable KPIs and 8 interactive charts over the dataset, plus a data explorer with CSV export |
| What-If Simulator | Adjust contract/tenure/charges/services/payment and see churn probability update live |
| About the Project | Pipeline overview, tech stack, skills demonstrated |

## Tech Stack

Python, Streamlit, Pandas, NumPy, Scikit-learn, Plotly, Joblib, Matplotlib, Seaborn, ReportLab (PDF export)

## ML Pipeline

```
Data Collection → Preprocessing → EDA → Feature Engineering → Encoding →
Standardization → Feature Selection → Model Training → Evaluation → Prediction
```

Feature engineering adds: `Avg Monthly Spend`, `Tenure Group`, `Total Services`, `Has Internet`, `Has Phone`.
Categorical variables are one-hot encoded (`drop_first=True`); numeric variables are standardized with a saved `StandardScaler`; the top 20 features (by mutual information) are selected for modelling.

## Models

- Logistic Regression
- Gaussian Naive Bayes
- K-Nearest Neighbors (K=5)

Model Consensus (available as a 4th "model" option) is a **project-level heuristic** — majority vote + average probability across the three trained models — not a separately trained ensemble.

## Dataset

IBM Telco Customer Churn dataset (`Telco_customer_churn.xlsx`), 7,043 customers, 33 raw columns.

## Project Structure

```
Telco_Customer_Churn_Project/
├── app.py                          # Streamlit entrypoint (routing + shell only)
├── pages_content/
│   ├── executive_dashboard.py
│   ├── churn_prediction.py
│   ├── customer_risk_profile.py
│   ├── model_performance.py
│   ├── churn_analytics.py
│   ├── whatif_simulator.py
│   └── about_project.py
├── utils/
│   ├── constants.py                # schema, colors, thresholds
│   ├── preprocessing.py            # cleaning, feature engineering, encoding, scaling
│   ├── model_loader.py             # cached loading of churn_models/*.pkl
│   ├── prediction.py                # multi-model prediction, risk scoring, recommendations
│   ├── analytics.py                # dataset KPIs, insights, live model evaluation
│   ├── components.py                # reusable UI (KPI cards, gauge, radar, heatmaps)
│   ├── report_generator.py         # CSV / TXT / PDF report builders
│   └── styling.py                   # CSS theme
├── churn_models/
│   ├── logistic_regression.pkl
│   ├── naive_bayes.pkl
│   ├── knn.pkl
│   ├── scaler.pkl
│   ├── selected_features.pkl
│   ├── churn_model_package.pkl     # consolidated bundle (preferred if present)
│   ├── metadata.json               # numeric/categorical feature lists, encoded column order
│   ├── categorical_categories.json # dropdown options per categorical field
│   └── geo_defaults.json           # dataset means for Latitude/Longitude/CLTV (not user-facing)
├── data/
│   └── Telco_customer_churn.xlsx
├── churn_analysis.ipynb
├── requirements.txt
└── README.md
```

## Installation

```bash
pip install -r requirements.txt
```

## How to Run

```bash
streamlit run app.py
```

The app will be available at `http://localhost:8501`.

## Notes on Preprocessing Consistency

The single most important correctness constraint in this project is that a
customer entered through the UI must be transformed **identically** to how
training rows were transformed. `utils/preprocessing.py` implements:

1. Same cleaning (`Total Charges` coercion + fill).
2. Same 5 engineered features.
3. Same one-hot encoding scheme (dummy columns match `encoded_columns` saved during training).
4. Same `StandardScaler` (loaded from `scaler.pkl`, never refit).
5. Same top-20 selected feature list and order (`selected_features.pkl`).

Two numeric training columns (`Latitude`, `Longitude`) and `CLTV` are present
in the training matrix but are not asked of the user in the form — they are
filled with dataset-mean defaults (`geo_defaults.json`) purely so the saved
scaler receives a complete row; none of the three ended up in the top-20
selected features actually used by the models.

## Model Performance Metrics

Metrics on the **Model Performance** page are computed live: the app
reproduces the exact `train_test_split(random_state=42, stratify=y)` used
in training and evaluates the already-trained models against the held-out
test set. Nothing is hardcoded.

## Screenshots

_Add screenshots here after running the app locally._

## Future Improvements

- Add SHAP-based explainability alongside the linear-coefficient view
- Support model retraining/versioning from within the app (with proper access control)
- Add authentication for multi-user deployment
- Persist prediction history to a database for longitudinal tracking
- Add hyperparameter tuning experiments (GridSearch/Optuna) as a comparison view
