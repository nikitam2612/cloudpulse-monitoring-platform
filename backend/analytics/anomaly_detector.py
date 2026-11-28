
import numpy as np
from sklearn.ensemble import IsolationForest
from sklearn.utils.validation import check_is_fitted


FEATURES = [
    "cpu_usage_percent",
    "memory_usage_percent",
    "response_latency_ms",
    "error_rate_percent",
]


class TelemetryAnomalyDetector:
    """Train on baseline telemetry and detect unusual new records."""

    def __init__(self):
        self.model = IsolationForest(
            n_estimators=100,
            contamination=0.15,
            random_state=42,
        )

    def _prepare_data(self, records: list[dict]) -> np.ndarray:
        """Validate telemetry and convert metrics into a numeric array."""

        if not records:
            raise ValueError("At least one telemetry record is required.")

        values = []

        for record in records:
            if not isinstance(record.get("service_name"), str):
                raise ValueError("Each record must have a service_name.")

            try:
                row = [float(record[feature]) for feature in FEATURES]
            except (KeyError, TypeError, ValueError):
                raise ValueError(
                    "Each record must contain valid numeric telemetry features."
                ) from None

            values.append(row)

        matrix = np.array(values, dtype=float)

        if not np.isfinite(matrix).all():
            raise ValueError("Telemetry contains invalid numeric values.")

        return matrix

    def train(self, baseline_records: list[dict]) -> None:
        """Train the model using historical baseline telemetry."""

        if len(baseline_records) < 5:
            raise ValueError(
                "At least five baseline records are required."
            )

        baseline_values = self._prepare_data(baseline_records)

        self.model.fit(baseline_values)

    def detect(self, records: list[dict]) -> list[dict]:
        """Classify new telemetry using the trained model."""

        check_is_fitted(self.model)

        values = self._prepare_data(records)

        predictions = self.model.predict(values)
        anomaly_scores = self.model.decision_function(values)

        results = []

        for record, prediction, score in zip(
            records,
            predictions,
            anomaly_scores,
        ):
            is_anomaly = bool(prediction == -1)

            results.append(
                {
                    "service_name": record["service_name"],
                    "is_anomaly": is_anomaly,
                    "anomaly_score": round(float(score), 4),
                    "classification": (
                        "anomaly" if is_anomaly else "normal"
                    ),
                }
            )

        return results
