"""
model_loader.py
================
Loads the trained artifacts saved by the notebook (`churn_models/*.pkl`).
Never retrains anything — this module only reads what training already
produced. Prefers the consolidated `churn_model_package.pkl` bundle when it
contains everything the app needs, and falls back to the individual files.
"""

from __future__ import annotations

import json
import os
from dataclasses import dataclass, field
from typing import Any

import joblib
import streamlit as st

MODEL_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "churn_models")

REQUIRED_INDIVIDUAL_FILES = [
    "logistic_regression.pkl",
    "naive_bayes.pkl",
    "knn.pkl",
    "scaler.pkl",
    "selected_features.pkl",
]


class ModelArtifactsError(Exception):
    """Raised when required model artifacts cannot be located/loaded."""


@dataclass
class ModelArtifacts:
    models: dict[str, Any] = field(default_factory=dict)  # friendly name -> fitted model
    scaler: Any = None
    selected_features: list[str] = field(default_factory=list)
    numeric_features: list[str] = field(default_factory=list)
    categorical_features: list[str] = field(default_factory=list)
    encoded_columns: list[str] = field(default_factory=list)
    categorical_options: dict[str, list[str]] = field(default_factory=dict)
    geo_defaults: dict[str, float] = field(default_factory=dict)


def _load_json(path: str, default: Any) -> Any:
    if os.path.exists(path):
        with open(path, "r") as f:
            return json.load(f)
    return default


@st.cache_resource(show_spinner="Loading trained models...")
def load_model_artifacts() -> ModelArtifacts:
    """Load models + scaler + feature metadata. Cached for the app session."""
    if not os.path.isdir(MODEL_DIR):
        raise ModelArtifactsError(
            "Model files not found. Please place the trained models inside the "
            "churn_models directory."
        )

    package_path = os.path.join(MODEL_DIR, "churn_model_package.pkl")
    package = None
    if os.path.exists(package_path):
        try:
            package = joblib.load(package_path)
        except Exception:
            package = None

    artifacts = ModelArtifacts()

    if package and all(k in package for k in ("logistic_model", "naive_bayes", "knn_model", "scaler", "selected_features")):
        artifacts.models = {
            "Logistic Regression": package["logistic_model"],
            "Naive Bayes": package["naive_bayes"],
            "KNN": package["knn_model"],
        }
        artifacts.scaler = package["scaler"]
        artifacts.selected_features = list(package["selected_features"])
        artifacts.numeric_features = list(package.get("numeric_features", []))
        artifacts.categorical_features = list(package.get("categorical_features", []))
        artifacts.encoded_columns = list(package.get("encoded_columns", []))
    else:
        missing = [f for f in REQUIRED_INDIVIDUAL_FILES if not os.path.exists(os.path.join(MODEL_DIR, f))]
        if missing:
            raise ModelArtifactsError(
                "Model files not found. Please place the trained models inside the "
                "churn_models directory. Missing: " + ", ".join(missing)
            )
        artifacts.models = {
            "Logistic Regression": joblib.load(os.path.join(MODEL_DIR, "logistic_regression.pkl")),
            "Naive Bayes": joblib.load(os.path.join(MODEL_DIR, "naive_bayes.pkl")),
            "KNN": joblib.load(os.path.join(MODEL_DIR, "knn.pkl")),
        }
        artifacts.scaler = joblib.load(os.path.join(MODEL_DIR, "scaler.pkl"))
        artifacts.selected_features = list(joblib.load(os.path.join(MODEL_DIR, "selected_features.pkl")))

    # Metadata that may not be embedded in older package files — load from
    # the sidecar JSON files generated alongside the models if needed.
    metadata = _load_json(os.path.join(MODEL_DIR, "metadata.json"), {})
    if not artifacts.numeric_features:
        artifacts.numeric_features = metadata.get("numeric_features", [])
    if not artifacts.categorical_features:
        artifacts.categorical_features = metadata.get("categorical_features", [])
    if not artifacts.encoded_columns:
        artifacts.encoded_columns = metadata.get("encoded_columns", [])

    artifacts.categorical_options = _load_json(
        os.path.join(MODEL_DIR, "categorical_categories.json"), {}
    )
    artifacts.geo_defaults = _load_json(
        os.path.join(MODEL_DIR, "geo_defaults.json"), {}
    )

    if not artifacts.numeric_features or not artifacts.encoded_columns:
        raise ModelArtifactsError(
            "Model metadata (feature names/order) could not be found. The app "
            "cannot safely reproduce the training preprocessing without it."
        )

    return artifacts


def artifacts_available() -> bool:
    package_path = os.path.join(MODEL_DIR, "churn_model_package.pkl")
    if os.path.exists(package_path):
        return True
    return all(os.path.exists(os.path.join(MODEL_DIR, f)) for f in REQUIRED_INDIVIDUAL_FILES)
