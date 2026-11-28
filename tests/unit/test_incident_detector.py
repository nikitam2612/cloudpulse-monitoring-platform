
from datetime import datetime, timezone
from types import SimpleNamespace

from backend.telemetry_service.app.schemas.telemetry import TelemetryRecord
from backend.telemetry_service.app.services.incident_detector import detect_incidents


class FakeQuery:
    def __init__(self, result=None):
        self.result = result

    def filter(self, *args, **kwargs):
        return self

    def first(self):
        return self.result


class FakeDatabase:
    def __init__(self):
        self.added_incidents = []
        self.registered_service = SimpleNamespace(
            service_name="payment-service"
        )

    def query(self, model):
        if model.__name__ == "Service":
            return FakeQuery(self.registered_service)

        return FakeQuery()

    def add(self, incident):
        self.added_incidents.append(incident)

    def commit(self):
        pass

    def refresh(self, incident):
        incident.id = len(self.added_incidents)


def make_telemetry(**overrides):
    data = {
        "service_name": "payment-service",
        "timestamp": datetime.now(timezone.utc),
        "cpu_usage_percent": 40,
        "memory_usage_percent": 50,
        "response_latency_ms": 100,
        "error_rate_percent": 0.5,
        "status": "healthy",
        "scenario": "normal",
    }

    data.update(overrides)
    return TelemetryRecord(**data)


def test_detect_high_cpu():
    db = FakeDatabase()
    record = make_telemetry(cpu_usage_percent=95)

    incidents = detect_incidents(record, db)

    assert len(incidents) == 1
    assert incidents[0].incident_type == "High CPU Usage"
    assert incidents[0].severity == "critical"


def test_detect_high_memory():
    db = FakeDatabase()
    record = make_telemetry(memory_usage_percent=95)

    incidents = detect_incidents(record, db)

    assert len(incidents) == 1
    assert incidents[0].incident_type == "High Memory Usage"
    assert incidents[0].severity == "critical"


def test_detect_high_latency():
    db = FakeDatabase()
    record = make_telemetry(response_latency_ms=500)

    incidents = detect_incidents(record, db)

    assert len(incidents) == 1
    assert incidents[0].incident_type == "High Latency"
    assert incidents[0].severity == "high"


def test_detect_high_error_rate():
    db = FakeDatabase()
    record = make_telemetry(error_rate_percent=5)

    incidents = detect_incidents(record, db)

    assert len(incidents) == 1
    assert incidents[0].incident_type == "High Error Rate"
    assert incidents[0].severity == "high"


def test_healthy_telemetry_creates_no_incident():
    db = FakeDatabase()
    record = make_telemetry()

    incidents = detect_incidents(record, db)

    assert incidents == []
    assert db.added_incidents == []
