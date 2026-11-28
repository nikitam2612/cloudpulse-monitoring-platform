
from pathlib import Path

import joblib

from backend.analytics.anomaly_detector import TelemetryAnomalyDetector


# Store the trained model inside backend/analytics/saved_models.
MODEL_DIR = Path(__file__).resolve().parent / "saved_models"
MODEL_PATH = MODEL_DIR / "isolation_forest.joblib"


class AnomalyModelManager:
    """Manage model training, persistence, and anomaly predictions."""

    def __init__(self):
        self.detector = TelemetryAnomalyDetector()
        self.is_trained = False
        self.baseline_record_count = 0

        # Load a previously trained model when available.
        self.load_model()

    def train(self, baseline_records: list[dict]) -> dict:
        """Train the detector and save the trained model."""

        self.detector.train(baseline_records)

        self.baseline_record_count = len(baseline_records)
        self.is_trained = True

        self.save_model()

        return self.get_status()

    def save_model(self) -> None:
        """Persist the trained model and its metadata."""

        if not self.is_trained:
            return

        MODEL_DIR.mkdir(parents=True, exist_ok=True)

        model_data = {
            "detector": self.detector,
            "baseline_record_count": self.baseline_record_count,
        }

        joblib.dump(model_data, MODEL_PATH)

    def load_model(self) -> bool:
        """Load a previously saved model if one exists."""

        if not MODEL_PATH.exists():
            return False

        model_data = joblib.load(MODEL_PATH)

        self.detector = model_data["detector"]
        self.baseline_record_count = model_data["baseline_record_count"]
        self.is_trained = True

        return True

    def detect(self, records: list[dict]) -> list[dict] | None:
        """Detect anomalies only when the model has been trained."""

        if not self.is_trained:
            return None

        return self.detector.detect(records)

    def get_status(self) -> dict:
        """Return the current model training status."""

        return {
            "is_trained": self.is_trained,
            "baseline_record_count": self.baseline_record_count,
            "algorithm": "Isolation Forest",
        }


# Shared model manager for the FastAPI application.
anomaly_model_manager = AnomalyModelManager()
