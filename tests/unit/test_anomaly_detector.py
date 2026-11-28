import pytest

from backend.analytics.anomaly_detector import TelemetryAnomalyDetector


@pytest.fixture
def baseline_telemetry():
    return [
        {
            "service_name": f"service-{i}",
            "cpu_usage_percent": 30 + i,
            "memory_usage_percent": 45 + i,
            "response_latency_ms": 80 + i * 2,
            "error_rate_percent": 0.2 + i * 0.05,
        }
        for i in range(10)
    ]


def test_model_trains_successfully(baseline_telemetry):
    detector = TelemetryAnomalyDetector()

    detector.train(baseline_telemetry)

    assert detector.model.offset_ is not None


def test_training_requires_at_least_five_records(baseline_telemetry):
    detector = TelemetryAnomalyDetector()

    with pytest.raises(ValueError, match="At least five"):
        detector.train(baseline_telemetry[:4])


def test_detection_requires_trained_model(baseline_telemetry):
    detector = TelemetryAnomalyDetector()

    with pytest.raises(Exception):
        detector.detect(baseline_telemetry[:1])


def test_invalid_telemetry_is_rejected(baseline_telemetry):
    detector = TelemetryAnomalyDetector()
    detector.train(baseline_telemetry)

    invalid_record = {
        "service_name": "test-service",
        "cpu_usage_percent": float("nan"),
        "memory_usage_percent": 50,
        "response_latency_ms": 100,
        "error_rate_percent": 0.5,
    }

    with pytest.raises(ValueError, match="invalid numeric values"):
        detector.detect([invalid_record])


def test_extreme_telemetry_is_detected(baseline_telemetry):
    detector = TelemetryAnomalyDetector()
    detector.train(baseline_telemetry)

    abnormal_record = {
        "service_name": "abnormal-service",
        "cpu_usage_percent": 99,
        "memory_usage_percent": 99,
        "response_latency_ms": 2500,
        "error_rate_percent": 20,
    }

    results = detector.detect([abnormal_record])

    assert results[0]["is_anomaly"] is True
    assert results[0]["classification"] == "anomaly"
