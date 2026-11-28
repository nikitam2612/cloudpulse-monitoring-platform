
from backend.analytics.anomaly_detector import TelemetryAnomalyDetector


class AnomalyModelManager:
    """Manage model training and telemetry anomaly predictions."""

    def __init__(self):
        self.detector = TelemetryAnomalyDetector()
        self.is_trained = False
        self.baseline_record_count = 0

    def train(self, baseline_records: list[dict]) -> dict:
        """Train the detector using historical baseline telemetry."""

        self.detector.train(baseline_records)

        self.is_trained = True
        self.baseline_record_count = len(baseline_records)

        return self.get_status()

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
