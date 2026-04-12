from __future__ import annotations

from datetime import datetime
from pathlib import Path
from typing import Any

import pandas as pd


ROOT_DIR = Path(__file__).resolve().parents[2]
LOG_PATH = ROOT_DIR / "app" / "data" / "prediction_log.csv"
LEGACY_LOG_PATH = ROOT_DIR / "app" / "data" / "dataset.csv"

LOG_COLUMNS = [
    "country",
    "state",
    "city",
    "station",
    "last_update",
    "selected_year",
    "selected_month",
    "latitude",
    "longitude",
    "pollutant_id",
    "pollutant_min",
    "pollutant_max",
    "pollutant_avg",
    "prediction_timestamp",
    "prediction_date",
    "prediction_hour",
    "pollutant_range",
    "temp_c",
    "humidity",
    "wind_speed",
    "predicted_aqi_category",
    "derived_aqi_category",
    "prediction_source",
]


class PredictionLogger:
    def __init__(self, log_path: Path | None = None) -> None:
        self.log_path = Path(log_path) if log_path else LOG_PATH
        self.log_path.parent.mkdir(parents=True, exist_ok=True)
        if not self.log_path.exists():
            pd.DataFrame(columns=LOG_COLUMNS).to_csv(self.log_path, index=False)
        self._ensure_columns()
        self._migrate_legacy_predictions()

    def append(self, payload: dict[str, Any]) -> Path:
        timestamp = datetime.now()
        selected_year = int(payload.get("selected_year", timestamp.year))
        selected_month = str(payload.get("selected_month", timestamp.strftime("%B")))
        month_number = int(payload.get("selected_month_number", timestamp.month))
        row = {
            "country": payload.get("country", "India"),
            "state": payload.get("state", "App Input"),
            "city": payload.get("city", "App Input"),
            "station": payload.get("station", "Streamlit Prediction"),
            "last_update": f"01-{month_number:02d}-{selected_year} 00:00:00",
            "selected_year": selected_year,
            "selected_month": selected_month,
            "latitude": payload.get("latitude"),
            "longitude": payload.get("longitude"),
            "pollutant_id": payload.get("pollutant_id"),
            "pollutant_min": payload.get("pollutant_min"),
            "pollutant_max": payload.get("pollutant_max"),
            "pollutant_avg": payload.get("predicted_pollutant_avg"),
            "prediction_timestamp": timestamp.isoformat(timespec="seconds"),
            "prediction_date": timestamp.date().isoformat(),
            "prediction_hour": timestamp.hour,
            "pollutant_range": payload.get("pollutant_range"),
            "temp_c": payload.get("temp_c"),
            "humidity": payload.get("humidity"),
            "wind_speed": payload.get("wind_speed"),
            "predicted_aqi_category": payload.get("predicted_aqi_category"),
            "derived_aqi_category": payload.get("derived_aqi_category"),
            "prediction_source": "streamlit_prediction",
            **payload,
        }
        frame = pd.DataFrame([row], columns=LOG_COLUMNS)
        frame.to_csv(self.log_path, mode="a", header=False, index=False)
        return self.log_path

    def load(self) -> pd.DataFrame:
        if not self.log_path.exists():
            return pd.DataFrame(columns=LOG_COLUMNS)
        self._ensure_columns()
        return pd.read_csv(self.log_path)

    def _ensure_columns(self) -> None:
        frame = pd.read_csv(self.log_path)
        changed = False
        if "pollutant_avg" not in frame.columns and "predicted_pollutant_avg" in frame.columns:
            frame["pollutant_avg"] = frame["predicted_pollutant_avg"]
            changed = True
        for column in LOG_COLUMNS:
            if column not in frame.columns:
                frame[column] = pd.NA
                changed = True
        if changed:
            frame = frame[LOG_COLUMNS]
            frame.to_csv(self.log_path, index=False)

    def _migrate_legacy_predictions(self) -> None:
        if not LEGACY_LOG_PATH.exists():
            return
        try:
            legacy = pd.read_csv(LEGACY_LOG_PATH)
        except Exception:
            return

        if legacy.empty or "prediction_timestamp" not in legacy.columns:
            return

        if "prediction_source" in legacy.columns:
            legacy = legacy[legacy["prediction_source"] == "streamlit_prediction"].copy()

        if legacy.empty:
            return

        current = pd.read_csv(self.log_path)
        if "prediction_timestamp" not in current.columns:
            return

        existing_timestamps = set(current["prediction_timestamp"].dropna().astype(str).tolist())
        legacy["prediction_timestamp"] = legacy["prediction_timestamp"].astype(str)
        missing = legacy[~legacy["prediction_timestamp"].isin(existing_timestamps)].copy()
        if missing.empty:
            return

        frame = missing.reindex(columns=LOG_COLUMNS)
        frame.to_csv(self.log_path, mode="a", header=False, index=False)
