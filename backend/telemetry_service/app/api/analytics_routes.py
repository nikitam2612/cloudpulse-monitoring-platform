
from fastapi import APIRouter, HTTPException
from pymongo.errors import PyMongoError

from app.core.database import telemetry_collection
from backend.analytics.model_manager import anomaly_model_manager

router = APIRouter()


@router.post("/analytics/train")
def train_anomaly_model():
    """Train the anomaly detector using historical healthy telemetry."""

    try:
        baseline_records = list(
            telemetry_collection.find(
                {
                    "status": "healthy",
                    "scenario": "normal",
                },
                {"_id": 0},
            )
            .sort("timestamp", -1)
            .limit(500)
        )

    except PyMongoError:
        raise HTTPException(
            status_code=503,
            detail="Could not retrieve baseline telemetry from MongoDB.",
        )

    if len(baseline_records) < 5:
        raise HTTPException(
            status_code=400,
            detail=(
                "At least five healthy, normal telemetry records "
                f"are required. Found {len(baseline_records)}."
            ),
        )

    try:
        model_status = anomaly_model_manager.train(baseline_records)

    except ValueError as exc:
        raise HTTPException(
            status_code=400,
            detail=str(exc),
        ) from exc

    return {
        "message": "Anomaly detection model trained successfully.",
        **model_status,
    }


@router.get("/analytics/status")
def get_anomaly_model_status():
    """Return the current anomaly detection model status."""

    return anomaly_model_manager.get_status()
