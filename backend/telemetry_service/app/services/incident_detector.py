
from sqlalchemy.orm import Session

from app.models.incident import Incident
from app.models.service import Service
from app.schemas.telemetry import TelemetryRecord


def detect_incidents(
    record: TelemetryRecord,
    db: Session,
) -> list[Incident]:
    """Detect abnormal telemetry and create incidents."""

    service = (
        db.query(Service)
        .filter(Service.service_name == record.service_name)
        .first()
    )

    # Only registered services can generate incidents.
    if not service:
        return []

    detected_issues = []

    if record.cpu_usage_percent > 85:
        detected_issues.append(
            {
                "incident_type": "High CPU Usage",
                "severity": "critical",
                "description": (
                    f"{record.service_name} CPU usage reached "
                    f"{record.cpu_usage_percent}%."
                ),
            }
        )

    if record.memory_usage_percent > 90:
        detected_issues.append(
            {
                "incident_type": "High Memory Usage",
                "severity": "critical",
                "description": (
                    f"{record.service_name} memory usage reached "
                    f"{record.memory_usage_percent}%."
                ),
            }
        )

    if record.response_latency_ms > 300:
        detected_issues.append(
            {
                "incident_type": "High Latency",
                "severity": "high",
                "description": (
                    f"{record.service_name} response latency reached "
                    f"{record.response_latency_ms} ms."
                ),
            }
        )

    if record.error_rate_percent > 2:
        detected_issues.append(
            {
                "incident_type": "High Error Rate",
                "severity": "high",
                "description": (
                    f"{record.service_name} error rate reached "
                    f"{record.error_rate_percent}%."
                ),
            }
        )

    created_incidents = []

    for issue in detected_issues:
        existing_incident = (
            db.query(Incident)
            .filter(
                Incident.service_name == record.service_name,
                Incident.incident_type == issue["incident_type"],
                Incident.status.in_(["open", "investigating"]),
            )
            .first()
        )

        if existing_incident:
            continue

        incident = Incident(
            service_name=record.service_name,
            incident_type=issue["incident_type"],
            severity=issue["severity"],
            description=issue["description"],
        )

        db.add(incident)
        created_incidents.append(incident)

    if created_incidents:
        db.commit()

        for incident in created_incidents:
            db.refresh(incident)

    return created_incidents
