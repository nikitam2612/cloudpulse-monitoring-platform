
from datetime import datetime, timezone
import random

import httpx


API_URL = "http://127.0.0.1:8001/api/v1/telemetry"


def generate_telemetry(service_name: str, scenario: str = "normal") -> dict:
    """Generate simulated telemetry for one microservice."""

    if scenario == "high_cpu":
        cpu = round(random.uniform(90, 99), 2)
        memory = round(random.uniform(50, 85), 2)
        latency = round(random.uniform(50, 250), 2)
        error_rate = round(random.uniform(0, 2), 2)

    elif scenario == "high_latency":
        cpu = round(random.uniform(40, 75), 2)
        memory = round(random.uniform(50, 85), 2)
        latency = round(random.uniform(500, 1500), 2)
        error_rate = round(random.uniform(0, 3), 2)

    elif scenario == "high_errors":
        cpu = round(random.uniform(40, 75), 2)
        memory = round(random.uniform(50, 85), 2)
        latency = round(random.uniform(50, 250), 2)
        error_rate = round(random.uniform(5, 20), 2)

    elif scenario == "normal":
        cpu = round(random.uniform(10, 70), 2)
        memory = round(random.uniform(20, 75), 2)
        latency = round(random.uniform(20, 250), 2)
        error_rate = round(random.uniform(0, 1), 2)

    else:
        raise ValueError(f"Unsupported scenario: {scenario}")

    if cpu > 85 or memory > 90:
        status = "critical"
    elif latency > 300 or error_rate > 2:
        status = "degraded"
    else:
        status = "healthy"

    return {
        "service_name": service_name,
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "cpu_usage_percent": cpu,
        "memory_usage_percent": memory,
        "response_latency_ms": latency,
        "error_rate_percent": error_rate,
        "status": status,
        "scenario": scenario,
    }


def generate_all_telemetry() -> list[dict]:
    """Generate telemetry for all three simulated services."""

    return [
        generate_telemetry("order-service", "normal"),
        generate_telemetry("payment-service", "high_latency"),
        generate_telemetry("inventory-service", "high_cpu"),
    ]


def send_telemetry(records: list[dict]) -> None:
    """Send generated telemetry records to the FastAPI service."""

    try:
        with httpx.Client(timeout=10.0) as client:
            for record in records:
                response = client.post(API_URL, json=record)
                response.raise_for_status()

                print(
                    f"Sent {record['service_name']}: "
                    f"HTTP {response.status_code}"
                )

    except httpx.HTTPError as error:
        print(f"Could not send telemetry to the API: {error}")
        raise


if __name__ == "__main__":
    print("CloudPulse Telemetry Simulator")
    print("=" * 45)

    telemetry_records = generate_all_telemetry()

    for record in telemetry_records:
        print(f"\nService: {record['service_name']}")
        for key, value in record.items():
            print(f"{key}: {value}")

    print("\nSending telemetry to CloudPulse API...")
    send_telemetry(telemetry_records)

    print("\nTelemetry submission completed.")
