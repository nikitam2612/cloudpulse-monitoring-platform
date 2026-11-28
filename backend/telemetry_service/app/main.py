
from fastapi import FastAPI

from app.api.routes import router as telemetry_router
from app.api.service_routes import router as service_router
from app.api.incident_routes import router as incident_router
from app.api.analytics_routes import router as analytics_router

app = FastAPI(
    title="CloudPulse Telemetry API",
    description="Backend API for collecting and monitoring microservice telemetry.",
    version="1.0.0",
)

app.include_router(telemetry_router, prefix="/api/v1")
app.include_router(service_router, prefix="/api/v1")
app.include_router(incident_router, prefix="/api/v1")
app.include_router(analytics_router, prefix="/api/v1")


@app.get("/")
def root():
    return {
        "message": "Welcome to CloudPulse",
        "docs": "/docs",
    }
