from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestClassifier, RandomForestRegressor
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder


ROOT_DIR = Path(__file__).resolve().parents[2]
DATASET_PATH = ROOT_DIR / "app" / "data" / "dataset.csv"

AQI_CATEGORY_ORDER = [
    "Good",
    "Satisfactory",
    "Moderate",
    "Poor",
    "Very Poor",
    "Severe",
]

MODEL_FEATURES = [
    "pollutant_id",
    "pollutant_min",
    "pollutant_max",
    "pollutant_range",
    "latitude",
    "longitude",
    "temp_c",
    "humidity",
    "wind_speed",
]


@dataclass
class PredictionResult:
    inputs: dict[str, Any]
    predicted_pollutant_avg: float
    predicted_aqi_category: str
    model_inputs: dict[str, Any]


def classify_aqi_category(value: float) -> str:
    if value <= 50:
        return "Good"
    if value <= 100:
        return "Satisfactory"
    if value <= 200:
        return "Moderate"
    if value <= 300:
        return "Poor"
    if value <= 400:
        return "Very Poor"
    return "Severe"


class AQIPredictionService:
    def __init__(self, dataset_path: Path | None = None) -> None:
        self.dataset_path = Path(dataset_path) if dataset_path else DATASET_PATH
        self._regressor: Pipeline | None = None
        self._classifier: Pipeline | None = None
        self._training_frame: pd.DataFrame | None = None
        self._feature_defaults: dict[str, float] | None = None
        self._pollutant_options: list[str] | None = None

    @property
    def pollutant_options(self) -> list[str]:
        self._ensure_models()
        return list(self._pollutant_options or [])

    @property
    def feature_defaults(self) -> dict[str, float]:
        self._ensure_models()
        return dict(self._feature_defaults or {})

    @property
    def training_frame(self) -> pd.DataFrame:
        self._ensure_models()
        assert self._training_frame is not None
        return self._training_frame.copy()

    def predict(self, raw_inputs: dict[str, Any]) -> PredictionResult:
        self._ensure_models()

        prepared = self._prepare_prediction_frame(raw_inputs)
        assert self._regressor is not None
        assert self._classifier is not None

        predicted_avg = float(self._regressor.predict(prepared)[0])
        predicted_category = str(self._classifier.predict(prepared)[0])

        clean_inputs = {
            "pollutant_id": str(prepared.at[0, "pollutant_id"]),
            "pollutant_min": float(prepared.at[0, "pollutant_min"]),
            "pollutant_max": float(prepared.at[0, "pollutant_max"]),
            "latitude": float(prepared.at[0, "latitude"]),
            "longitude": float(prepared.at[0, "longitude"]),
            "temp_c": float(prepared.at[0, "temp_c"]),
            "humidity": float(prepared.at[0, "humidity"]),
            "wind_speed": float(prepared.at[0, "wind_speed"]),
        }

        return PredictionResult(
            inputs=clean_inputs,
            predicted_pollutant_avg=round(predicted_avg, 2),
            predicted_aqi_category=predicted_category,
            model_inputs={
                **clean_inputs,
                "pollutant_range": float(prepared.at[0, "pollutant_range"]),
                "derived_aqi_category": classify_aqi_category(predicted_avg),
            },
        )

    def _ensure_models(self) -> None:
        if self._regressor is not None and self._classifier is not None:
            return

        frame = self._load_training_frame()
        self._training_frame = frame
        self._pollutant_options = sorted(frame["pollutant_id"].unique().tolist())
        self._feature_defaults = {
            "pollutant_min": float(round(frame["pollutant_min"].median(), 2)),
            "pollutant_max": float(round(frame["pollutant_max"].median(), 2)),
            "latitude": float(round(frame["latitude"].median(), 6)),
            "longitude": float(round(frame["longitude"].median(), 6)),
            "temp_c": float(round(frame["temp_c"].median(), 2)),
            "humidity": float(round(frame["humidity"].median(), 2)),
            "wind_speed": float(round(frame["wind_speed"].median(), 2)),
        }

        preprocessor = ColumnTransformer(
            transformers=[
                ("pollutant", OneHotEncoder(handle_unknown="ignore"), ["pollutant_id"]),
                (
                    "numeric",
                    "passthrough",
                    [
                        "pollutant_min",
                        "pollutant_max",
                        "pollutant_range",
                        "latitude",
                        "longitude",
                        "temp_c",
                        "humidity",
                        "wind_speed",
                    ],
                ),
            ]
        )

        feature_frame = frame[MODEL_FEATURES]

        self._regressor = Pipeline(
            steps=[
                ("preprocessor", preprocessor),
                (
                    "model",
                    RandomForestRegressor(
                        n_estimators=100,
                        random_state=42,
                        n_jobs=1,
                    ),
                ),
            ]
        )
        self._regressor.fit(feature_frame, frame["pollutant_avg"])

        self._classifier = Pipeline(
            steps=[
                ("preprocessor", preprocessor),
                (
                    "model",
                    RandomForestClassifier(
                        n_estimators=100,
                        random_state=42,
                        n_jobs=1,
                    ),
                ),
            ]
        )
        self._classifier.fit(feature_frame, frame["aqi_category"])

    def _load_training_frame(self) -> pd.DataFrame:
        frame = pd.read_csv(self.dataset_path)
        clean = frame.copy()
        clean["pollutant_min"] = pd.to_numeric(clean["pollutant_min"], errors="coerce")
        clean["pollutant_max"] = pd.to_numeric(clean["pollutant_max"], errors="coerce")
        clean["pollutant_avg"] = pd.to_numeric(clean["pollutant_avg"], errors="coerce")
        clean["latitude"] = pd.to_numeric(clean["latitude"], errors="coerce")
        clean["longitude"] = pd.to_numeric(clean["longitude"], errors="coerce")

        clean = clean.drop_duplicates()
        clean = clean.dropna(
            subset=["pollutant_id", "pollutant_min", "pollutant_max", "pollutant_avg", "latitude", "longitude"]
        )
        clean = clean.loc[
            (clean["pollutant_min"] >= 0)
            & (clean["pollutant_max"] >= clean["pollutant_min"])
            & (clean["pollutant_avg"] >= clean["pollutant_min"])
            & (clean["pollutant_avg"] <= clean["pollutant_max"])
        ].copy()

        clean["pollutant_id"] = clean["pollutant_id"].astype(str).str.strip().str.upper()
        clean["pollutant_range"] = clean["pollutant_max"] - clean["pollutant_min"]
        clean["aqi_category"] = clean["pollutant_avg"].apply(classify_aqi_category)

        rng = np.random.default_rng(42)
        clean["temp_c"] = rng.uniform(15, 42, len(clean)).round(2)
        clean["humidity"] = rng.uniform(20, 95, len(clean)).round(2)
        clean["wind_speed"] = rng.uniform(0.5, 12, len(clean)).round(2)

        return clean.reset_index(drop=True)

    def _prepare_prediction_frame(self, raw_inputs: dict[str, Any]) -> pd.DataFrame:
        defaults = self.feature_defaults
        pollutant_min = float(raw_inputs["pollutant_min"])
        pollutant_max = float(raw_inputs["pollutant_max"])

        if pollutant_max < pollutant_min:
            raise ValueError("pollutant_max must be greater than or equal to pollutant_min.")

        payload = {
            "pollutant_id": str(raw_inputs["pollutant_id"]).strip().upper(),
            "pollutant_min": pollutant_min,
            "pollutant_max": pollutant_max,
            "pollutant_range": pollutant_max - pollutant_min,
            "latitude": float(raw_inputs.get("latitude", defaults["latitude"])),
            "longitude": float(raw_inputs.get("longitude", defaults["longitude"])),
            "temp_c": float(raw_inputs.get("temp_c", defaults["temp_c"])),
            "humidity": float(raw_inputs.get("humidity", defaults["humidity"])),
            "wind_speed": float(raw_inputs.get("wind_speed", defaults["wind_speed"])),
        }

        return pd.DataFrame([payload], columns=MODEL_FEATURES)
