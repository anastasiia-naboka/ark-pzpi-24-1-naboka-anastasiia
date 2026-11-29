from datetime import datetime
from pydantic import BaseModel
from app.models.deployment import DeploymentStatus

class DeploymentCreate(BaseModel):
    config_id: int
    target_group_id: int

class DeploymentResponse(BaseModel):
    id: int
    config_id: int
    target_group_id: int
    status: DeploymentStatus
    created_at: datetime

    class Config:
        from_attributes = True