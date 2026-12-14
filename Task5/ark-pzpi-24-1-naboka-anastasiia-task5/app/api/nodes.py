from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.models.node import RobotNode, NodeStatus
from app.schemas.node import NodeCreate, NodeResponse

router = APIRouter(prefix="/api/v1/nodes", tags=["Robot Nodes"])


@router.post("", response_model=NodeResponse)
def register_node(node_in: NodeCreate, db: Session = Depends(get_db)):
    existing = db.query(RobotNode).filter(RobotNode.node_uid == node_in.node_uid).first()
    if existing:
        raise HTTPException(status_code=400, detail="Robot Node already registered")

    node = RobotNode(
        node_uid=node_in.node_uid,
        mac_address=node_in.mac_address,
        group_id=node_in.group_id,
        status=NodeStatus.ONLINE
    )
    db.add(node)
    db.commit()
    db.refresh(node)
    return node


@router.get("", response_model=list[NodeResponse])
def get_nodes(db: Session = Depends(get_db)):
    return db.query(RobotNode).all()