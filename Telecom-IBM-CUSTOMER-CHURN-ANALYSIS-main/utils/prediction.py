"""
prediction.py
==============
Runs a customer record through the loaded models and turns raw probabilities
into the risk levels, risk-factor breakdowns, and retention recommendations
shown across the app.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from utils.constants import RISK_THRESHOLDS
from utils.model_loader import ModelArtifacts
from utils.preprocessing import transform_single_input


@dataclass
class ModelPrediction:
    model_name: str
    probability: float
    predicted_class: int  # 0 = No Churn, 1 = Churn


@dataclass
class PredictionResult:
    per_model: list[ModelPrediction] = field(default_factory=list)
    consensus_probability: float = 0.0
    consensus_votes_churn: int = 0
    consensus_total: int = 0
    selected_model: str = "Model Consensus"
    display_probability: float = 0.0
    predicted_class: int = 0
    risk_level: str = "LOW"


def calculate_risk_level(probability: float) -> str:
    if probability < RISK_THRESHOLDS["low"]:
        return "LOW"
    if probability < RISK_THRESHOLDS["medium"]:
        return "MEDIUM"
    return "HIGH"


def run_all_models(raw: dict[str, Any], artifacts: ModelArtifacts) -> list[ModelPrediction]:
    X = transform_single_input(
        raw=raw,
        scaler=artifacts.scaler,
        numeric_features=artifacts.numeric_features,
        encoded_columns=artifacts.encoded_columns,
        selected_features=artifacts.selected_features,
        geo_defaults=artifacts.geo_defaults,
    )

    predictions = []
    for name, model in artifacts.models.items():
        proba = float(model.predict_proba(X)[:, 1][0])
        pred_class = int(proba >= 0.5)
        predictions.append(ModelPrediction(model_name=name, probability=proba, predicted_class=pred_class))
    return predictions


def build_prediction_result(raw: dict[str, Any], artifacts: ModelArtifacts,
                             selected_model: str = "Model Consensus") -> PredictionResult:
    per_model = run_all_models(raw, artifacts)

    votes_churn = sum(p.predicted_class for p in per_model)
    avg_prob = sum(p.probability for p in per_model) / len(per_model) if per_model else 0.0

    result = PredictionResult(
        per_model=per_model,
        consensus_probability=avg_prob,
        consensus_votes_churn=votes_churn,
        consensus_total=len(per_model),
        selected_model=selected_model,
    )

    if selected_model == "Model Consensus":
        result.display_probability = avg_prob
        result.predicted_class = int(votes_churn > len(per_model) / 2)
    else:
        match = next((p for p in per_model if p.model_name == selected_model), None)
        if match is None:
            match = per_model[0]
        result.display_probability = match.probability
        result.predicted_class = match.predicted_class

    result.risk_level = calculate_risk_level(result.display_probability)
    return result


# ---------------------------------------------------------------------------
# Risk factors / protective factors — rule-based, grounded only in the raw
# input the customer actually has (no unsupported claims).
# ---------------------------------------------------------------------------
def identify_risk_factors(raw: dict[str, Any]) -> tuple[list[str], list[str]]:
    risk_factors = []
    protective_factors = []

    if raw.get("Contract") == "Month-to-month":
        risk_factors.append("Month-to-month contract")
    elif raw.get("Contract") in ("One year", "Two year"):
        protective_factors.append("Long-term contract")

    if raw.get("Monthly Charges", 0) >= 70:
        risk_factors.append("High monthly charges")

    if raw.get("Tenure Months", 0) <= 12:
        risk_factors.append("Short tenure (new customer)")
    elif raw.get("Tenure Months", 0) >= 48:
        protective_factors.append("Long tenure")

    if raw.get("Tech Support") == "No":
        risk_factors.append("No tech support")
    if raw.get("Online Security") == "No":
        risk_factors.append("No online security")

    if raw.get("Internet Service") == "Fiber optic":
        risk_factors.append("Fiber optic internet (historically higher churn segment)")

    if raw.get("Payment Method") == "Electronic check":
        risk_factors.append("Pays by electronic check")
    elif raw.get("Payment Method") in ("Bank transfer (automatic)", "Credit card (automatic)"):
        protective_factors.append("Automatic payment method")

    service_flags = ["Online Security", "Online Backup", "Device Protection",
                      "Tech Support", "Streaming TV", "Streaming Movies"]
    active_services = sum(1 for s in service_flags if raw.get(s) == "Yes")
    if active_services >= 4:
        protective_factors.append("Multiple active services")

    if raw.get("Paperless Billing") == "Yes":
        risk_factors.append("Paperless billing")

    if raw.get("Dependents") == "Yes" or raw.get("Partner") == "Yes":
        protective_factors.append("Has partner/dependents (household stability)")

    return risk_factors, protective_factors


def generate_recommendations(raw: dict[str, Any], risk_factors: list[str]) -> list[str]:
    """Conditional, rule-based retention actions — only shown when relevant."""
    recs = []

    if raw.get("Contract") == "Month-to-month":
        recs.append("Consider offering a discounted annual or two-year contract.")

    if raw.get("Monthly Charges", 0) >= 70:
        recs.append("Consider a personalized pricing plan or service bundle discount.")

    if raw.get("Tech Support") == "No":
        recs.append("Offer a complimentary technical support package.")

    if raw.get("Online Security") == "No":
        recs.append("Introduce the customer to the online security add-on.")

    if raw.get("Tenure Months", 0) <= 12:
        recs.append("Provide an onboarding check-in or loyalty incentive for new customers.")

    if raw.get("Payment Method") == "Electronic check":
        recs.append("Encourage a switch to automatic payment (bank transfer or credit card).")

    if len(risk_factors) >= 4:
        recs.append("Prioritize this customer for proactive retention outreach — multiple risk factors detected.")

    if not recs:
        recs.append("No immediate retention action required — customer profile looks stable.")

    return recs
