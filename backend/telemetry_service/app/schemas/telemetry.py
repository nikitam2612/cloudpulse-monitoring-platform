
from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field


class TelemetryRecord(BaseModel):
    service_name: str = Field(min_length=1)
    timestamp: datetime

    cpu_usage_percent: float = Field(ge=0, le=100)
    memory_usage_percent: float = Field(ge=0, le=100)

    response_latency_ms: float = Field(ge=0)
    error_rate_percent: float = Field(ge=0, le=100)

    status: Literal["healthy", "degraded", "critical"]

    scenario: Literal[
        "normal",
        "high_cpu",
        "high_latency",
        "high_errors",
    ] = "normal"
