from typing import Optional
from pydantic import BaseModel
from app.models.node import NodeStatus

class NodeCreate(BaseModel):
    node_uid: str
    mac_address: str
    group_id: Optional[int] = None

class NodeResponse(BaseModel):
    id: int
    node_uid: str
    mac_address: str
    status: NodeStatus
    group_id: Optional[int]
    current_config_id: Optional[int]

    class Config:
        from_attributes = True