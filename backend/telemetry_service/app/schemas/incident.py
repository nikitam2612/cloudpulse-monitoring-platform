
from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class IncidentCreate(BaseModel):
    service_name: str = Field(min_length=1, max_length=100)

    incident_type: str = Field(
        min_length=1,
        max_length=50,
    )

    severity: Literal["low", "medium", "high", "critical"]

    description: str = Field(min_length=1)

    
class IncidentStatusUpdate(BaseModel):
    status: Literal["open", "investigating", "resolved"]


class IncidentResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    service_name: str
    incident_type: str
    severity: str
    description: str
    status: str
    created_at: datetime
