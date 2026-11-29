from datetime import datetime
from typing import Dict, Any
from pydantic import BaseModel

class ConfigCreate(BaseModel):
    version: str
    parameters: Dict[str, Any]

class ConfigResponse(BaseModel):
    id: int
    version: str
    parameters: str
    checksum_sha256: str
    created_at: datetime

    class Config:
        from_attributes = True