
from fastapi import APIRouter, Depends, HTTPException
from pymongo.errors import PyMongoError
from sqlalchemy.orm import Session

from app.core.database import telemetry_collection
from app.core.dependencies import get_db
from app.models.incident import Incident
from app.models.service import Service
from app.schemas.telemetry import TelemetryRecord
from app.services.incident_detector import detect_incidents
from backend.analytics.model_manager import anomaly_model_manager

router = APIRouter()


@router.get("/health")
def health_check():
    return {
        "status": "operational",
        "service": "CloudPulse Telemetry API",
    }


@router.post("/telemetry")
def receive_telemetry(
    record: TelemetryRecord,
    db: Session = Depends(get_db),
):
    # Step 1: Store incoming telemetry in MongoDB.
    try:
        record_data = record.model_dump()
        result = telemetry_collection.insert_one(record_data)

    except PyMongoError:
        raise HTTPException(
            status_code=503,
            detail="Could not save telemetry to MongoDB.",
        )

    # Step 2: Run existing threshold-based incident detection.
    try:
        detected_incidents = detect_incidents(record, db)

    except Exception as exc:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Telemetry was saved, but incident detection failed.",
        ) from exc

    # Step 3: Run ML-based anomaly detection if the model is trained.
    ml_detection = None
    ml_incidents = []

    try:
        predictions = anomaly_model_manager.detect([record_data])

        if predictions is not None:
            ml_detection = predictions[0]

            if ml_detection["is_anomaly"]:
                # Only registered services can generate incidents.
                service = (
                    db.query(Service)
                    .filter(
                        Service.service_name == record.service_name
                    )
                    .first()
                )

                if service:
                    existing_incident = (
                        db.query(Incident)
                        .filter(
                            Incident.service_name == record.service_name,
                            Incident.incident_type == "ML Anomaly Detected",
                            Incident.status.in_(
                                ["open", "investigating"]
                            ),
                        )
                        .first()
                    )

                    # Avoid duplicate active ML incidents.
                    if not existing_incident:
                        incident = Incident(
                            service_name=record.service_name,
                            incident_type="ML Anomaly Detected",
                            severity="high",
                            description=(
                                f"Isolation Forest detected unusual "
                                f"telemetry for {record.service_name}. "
                                f"Anomaly score: "
                                f"{ml_detection['anomaly_score']}."
                            ),
                        )

                        db.add(incident)
                        db.commit()
                        db.refresh(incident)

                        ml_incidents.append(incident)

    except Exception as exc:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail=(
                "Telemetry was saved, but anomaly detection failed."
            ),
        ) from exc

    # Step 4: Combine incidents created by both detection systems.
    all_incidents = detected_incidents + ml_incidents

    return {
        "message": "Telemetry received successfully",
        "id": str(result.inserted_id),
        "service_name": record.service_name,
        "status": record.status,
        "incidents_created": len(all_incidents),
        "incidents": [
            {
                "id": incident.id,
                "incident_type": incident.incident_type,
                "severity": incident.severity,
            }
            for incident in all_incidents
        ],
        "ml_detection": (
            {
                "classification": ml_detection["classification"],
                "is_anomaly": ml_detection["is_anomaly"],
                "anomaly_score": ml_detection["anomaly_score"],
            }
            if ml_detection is not None
            else None
        ),
    }


@router.get("/telemetry")
def get_telemetry():
    try:
        records = list(
            telemetry_collection.find()
            .sort("timestamp", -1)
            .limit(100)
        )

        for record in records:
            record["_id"] = str(record["_id"])

        return {
            "total_records": telemetry_collection.count_documents({}),
            "records": records,
        }

    except PyMongoError:
        raise HTTPException(
            status_code=503,
            detail="Could not retrieve telemetry from MongoDB.",
        )
