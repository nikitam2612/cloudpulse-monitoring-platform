
from types import SimpleNamespace

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.main import app
from app.core.dependencies import get_db
from app.core.postgres import Base
from app.models import Service


class FakeTelemetryCollection:
    """Replace MongoDB with a lightweight test collection."""

    def insert_one(self, record):
        self.last_record = record
        return SimpleNamespace(inserted_id="test-telemetry-id")


@pytest.fixture
def client(monkeypatch):
    """Create an isolated test client with temporary databases."""

    # Create an isolated in-memory SQLite database.
    test_engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )

    TestingSessionLocal = sessionmaker(
        autocommit=False,
        autoflush=False,
        bind=test_engine,
    )

    Base.metadata.create_all(bind=test_engine)

    def override_get_db():
        db = TestingSessionLocal()
        try:
            yield db
        finally:
            db.close()

    # Replace the production database dependency.
    app.dependency_overrides[get_db] = override_get_db

    # Replace MongoDB collection access.
    fake_collection = FakeTelemetryCollection()

    monkeypatch.setattr(
        "app.api.routes.telemetry_collection",
        fake_collection,
    )

    # Disable the real ML model by default.
    # This keeps rule-based tests independent of saved model files.
    # Individual ML tests override this mock with simulated predictions.
    monkeypatch.setattr(
        "app.api.routes.anomaly_model_manager.detect",
        lambda records: None,
    )

    # Register a service in the temporary database.
    db = TestingSessionLocal()
    db.add(
        Service(
            service_name="payment-service",
            description="Payment processing service",
        )
    )
    db.commit()
    db.close()

    with TestClient(app) as test_client:
        yield test_client

    app.dependency_overrides.clear()
    Base.metadata.drop_all(bind=test_engine)
    test_engine.dispose()


def test_telemetry_api_creates_high_latency_incident(client):
    response = client.post(
        "/api/v1/telemetry",
        json={
            "service_name": "payment-service",
            "timestamp": "2026-11-28T10:50:00Z",
            "cpu_usage_percent": 65,
            "memory_usage_percent": 70,
            "response_latency_ms": 850,
            "error_rate_percent": 1,
            "status": "degraded",
            "scenario": "high_latency",
        },
    )

    assert response.status_code == 200

    data = response.json()

    assert data["message"] == "Telemetry received successfully"
    assert data["incidents_created"] == 1
    assert data["incidents"][0]["incident_type"] == "High Latency"
    assert data["incidents"][0]["severity"] == "high"

    # Verify that the incident is also available through the API.
    incidents_response = client.get("/api/v1/incidents")

    assert incidents_response.status_code == 200

    incidents = incidents_response.json()

    assert len(incidents) == 1
    assert incidents[0]["service_name"] == "payment-service"
    assert incidents[0]["status"] == "open"


def test_repeated_telemetry_does_not_create_duplicate_incidents(client):
    telemetry = {
        "service_name": "payment-service",
        "timestamp": "2026-11-28T10:50:00Z",
        "cpu_usage_percent": 65,
        "memory_usage_percent": 70,
        "response_latency_ms": 850,
        "error_rate_percent": 1,
        "status": "degraded",
        "scenario": "high_latency",
    }

    # First request should create an incident.
    first_response = client.post(
        "/api/v1/telemetry",
        json=telemetry,
    )

    assert first_response.status_code == 200
    assert first_response.json()["incidents_created"] == 1

    # Second request should not create another active incident.
    second_response = client.post(
        "/api/v1/telemetry",
        json=telemetry,
    )

    assert second_response.status_code == 200
    assert second_response.json()["incidents_created"] == 0

    # Only one active incident should exist.
    incidents_response = client.get("/api/v1/incidents")

    assert incidents_response.status_code == 200
    assert len(incidents_response.json()) == 1


def test_invalid_telemetry_is_rejected(client):
    response = client.post(
        "/api/v1/telemetry",
        json={
            "service_name": "payment-service",
            "timestamp": "2026-11-28T10:50:00Z",
            "cpu_usage_percent": 150,
            "memory_usage_percent": 70,
            "response_latency_ms": 100,
            "error_rate_percent": 1,
            "status": "healthy",
            "scenario": "normal",
        },
    )

    assert response.status_code == 422


def test_ml_anomaly_creates_incident(client, monkeypatch):
    # Simulate an ML model detecting an anomaly.
    monkeypatch.setattr(
        "app.api.routes.anomaly_model_manager.detect",
        lambda records: [
            {
                "service_name": records[0]["service_name"],
                "is_anomaly": True,
                "anomaly_score": -0.1133,
                "classification": "anomaly",
            }
        ],
    )

    response = client.post(
        "/api/v1/telemetry",
        json={
            "service_name": "payment-service",
            "timestamp": "2026-11-28T12:00:00Z",
            "cpu_usage_percent": 82,
            "memory_usage_percent": 88,
            "response_latency_ms": 280,
            "error_rate_percent": 1.8,
            "status": "healthy",
            "scenario": "normal",
        },
    )

    assert response.status_code == 200

    data = response.json()

    assert data["ml_detection"]["is_anomaly"] is True
    assert data["ml_detection"]["classification"] == "anomaly"
    assert data["incidents_created"] == 1
    assert data["incidents"][0]["incident_type"] == "ML Anomaly Detected"


def test_repeated_ml_anomaly_does_not_create_duplicate_incidents(
    client,
    monkeypatch,
):
    # Simulate consistent anomaly predictions.
    monkeypatch.setattr(
        "app.api.routes.anomaly_model_manager.detect",
        lambda records: [
            {
                "service_name": records[0]["service_name"],
                "is_anomaly": True,
                "anomaly_score": -0.1133,
                "classification": "anomaly",
            }
        ],
    )

    telemetry = {
        "service_name": "payment-service",
        "timestamp": "2026-11-28T12:05:00Z",
        "cpu_usage_percent": 82,
        "memory_usage_percent": 88,
        "response_latency_ms": 280,
        "error_rate_percent": 1.8,
        "status": "healthy",
        "scenario": "normal",
    }

    # First request creates an ML incident.
    first_response = client.post(
        "/api/v1/telemetry",
        json=telemetry,
    )

    assert first_response.status_code == 200
    assert first_response.json()["incidents_created"] == 1

    # Second request must not create a duplicate.
    second_response = client.post(
        "/api/v1/telemetry",
        json=telemetry,
    )

    assert second_response.status_code == 200
    assert second_response.json()["ml_detection"]["is_anomaly"] is True
    assert second_response.json()["incidents_created"] == 0

    # Verify only one ML incident exists.
    incidents_response = client.get("/api/v1/incidents")

    assert incidents_response.status_code == 200

    incidents = incidents_response.json()

    ml_incidents = [
        incident
        for incident in incidents
        if incident["incident_type"] == "ML Anomaly Detected"
    ]

    assert len(ml_incidents) == 1
