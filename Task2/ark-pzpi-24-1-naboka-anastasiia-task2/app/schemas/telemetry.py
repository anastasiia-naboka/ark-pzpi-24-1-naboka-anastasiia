from typing import Optional
from datetime import datetime
from pydantic import BaseModel

class TelemetryCreate(BaseModel):
    node_uid: str
    temperature: float
    distance: float
    error_code: Optional[str] = "NONE"
    status: Optional[str] = "OK"

class TelemetryResponse(BaseModel):
    id: int
    node_id: int
    deployment_id: Optional[int]
    temperature: float
    distance: float
    error_code: str
    status: str
    timestamp: datetime

    class Config:
        from_attributes = True