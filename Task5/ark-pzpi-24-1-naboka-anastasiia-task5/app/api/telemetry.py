from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.models.node import RobotNode, NodeStatus
from app.models.telemetry import TelemetryLog
from app.schemas.telemetry import TelemetryCreate, TelemetryResponse

router = APIRouter(prefix="/api/v1/telemetry", tags=["Telemetry"])

@router.post("", response_model=TelemetryResponse)
def ingest_telemetry(telem_in: TelemetryCreate, db: Session = Depends(get_db)):
    node = db.query(RobotNode).filter(RobotNode.node_uid == telem_in.node_uid).first()
    if not node:
        raise HTTPException(status_code=404, detail="Node UID not found")

    status_flag = telem_in.status
    if telem_in.temperature > 75.0:
        status_flag = "CRITICAL_TEMP"
        node.status = NodeStatus.FAULT
    else:
        node.status = NodeStatus.ONLINE

    log_entry = TelemetryLog(
        node_id=node.id,
        temperature=telem_in.temperature,
        distance=telem_in.distance,
        error_code=telem_in.error_code,
        status=status_flag
    )
    db.add(log_entry)
    db.commit()
    db.refresh(log_entry)
    return log_entry