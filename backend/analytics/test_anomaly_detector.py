
from backend.analytics.anomaly_detector import TelemetryAnomalyDetector


baseline_telemetry = [
    {
        "service_name": "order-service",
        "cpu_usage_percent": 30,
        "memory_usage_percent": 45,
        "response_latency_ms": 80,
        "error_rate_percent": 0.2,
    },
    {
        "service_name": "payment-service",
        "cpu_usage_percent": 40,
        "memory_usage_percent": 55,
        "response_latency_ms": 100,
        "error_rate_percent": 0.5,
    },
    {
        "service_name": "inventory-service",
        "cpu_usage_percent": 35,
        "memory_usage_percent": 48,
        "response_latency_ms": 90,
        "error_rate_percent": 0.3,
    },
    {
        "service_name": "shipping-service",
        "cpu_usage_percent": 45,
        "memory_usage_percent": 52,
        "response_latency_ms": 110,
        "error_rate_percent": 0.4,
    },
    {
        "service_name": "notification-service",
        "cpu_usage_percent": 38,
        "memory_usage_percent": 50,
        "response_latency_ms": 95,
        "error_rate_percent": 0.2,
    },
    {
        "service_name": "order-service",
        "cpu_usage_percent": 32,
        "memory_usage_percent": 46,
        "response_latency_ms": 85,
        "error_rate_percent": 0.3,
    },
    {
        "service_name": "payment-service",
        "cpu_usage_percent": 42,
        "memory_usage_percent": 57,
        "response_latency_ms": 105,
        "error_rate_percent": 0.4,
    },
    {
        "service_name": "inventory-service",
        "cpu_usage_percent": 36,
        "memory_usage_percent": 49,
        "response_latency_ms": 92,
        "error_rate_percent": 0.2,
    },
    {
        "service_name": "shipping-service",
        "cpu_usage_percent": 43,
        "memory_usage_percent": 54,
        "response_latency_ms": 108,
        "error_rate_percent": 0.5,
    },
    {
        "service_name": "notification-service",
        "cpu_usage_percent": 39,
        "memory_usage_percent": 51,
        "response_latency_ms": 98,
        "error_rate_percent": 0.3,
    },
]


incoming_telemetry = [
    {
        "service_name": "order-service",
        "cpu_usage_percent": 34,
        "memory_usage_percent": 47,
        "response_latency_ms": 88,
        "error_rate_percent": 0.2,
    },
    {
        "service_name": "payment-service",
        "cpu_usage_percent": 43,
        "memory_usage_percent": 56,
        "response_latency_ms": 105,
        "error_rate_percent": 0.4,
    },
    {
        "service_name": "notification-service",
        "cpu_usage_percent": 98,
        "memory_usage_percent": 97,
        "response_latency_ms": 2000,
        "error_rate_percent": 18,
    },
]


if __name__ == "__main__":
    detector = TelemetryAnomalyDetector()

    print("Training CloudPulse anomaly detection model...")
    detector.train(baseline_telemetry)

    print("Model training completed.")

    results = detector.detect(incoming_telemetry)

    print("\nCloudPulse Anomaly Detection Results")
    print("=" * 45)

    for result in results:
        print(
            f"\nService: {result['service_name']}"
            f"\nClassification: {result['classification']}"
            f"\nAnomaly: {result['is_anomaly']}"
            f"\nAnomaly Score: {result['anomaly_score']}"
        )
