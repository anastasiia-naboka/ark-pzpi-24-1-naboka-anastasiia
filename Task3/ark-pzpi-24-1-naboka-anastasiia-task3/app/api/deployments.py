from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.models.deployment import Deployment, DeploymentStatus
from app.models.configuration import Configuration
from app.models.node import RobotNode, NodeStatus
from app.schemas.deployment import DeploymentCreate, DeploymentResponse

router = APIRouter(prefix="/api/v1/deployments", tags=["Deployments"])


@router.post("/canary", response_model=DeploymentResponse)
def start_canary_deployment(dep_in: DeploymentCreate, db: Session = Depends(get_db)):
    config = db.query(Configuration).filter(Configuration.id == dep_in.config_id).first()
    if not config:
        raise HTTPException(status_code=404, detail="Configuration not found")

    deployment = Deployment(
        config_id=dep_in.config_id,
        target_group_id=dep_in.target_group_id,
        status=DeploymentStatus.STAGED_CANARY
    )
    db.add(deployment)
    db.commit()
    db.refresh(deployment)
    return deployment


@router.post("/{deployment_id}/rollback")
def rollback_deployment(deployment_id: int, db: Session = Depends(get_db)):
    deployment = db.query(Deployment).filter(Deployment.id == deployment_id).first()
    if not deployment:
        raise HTTPException(status_code=404, detail="Deployment not found")

    deployment.status = DeploymentStatus.ROLLED_BACK
    db.commit()
    return {"message": f"Deployment {deployment_id} status changed to ROLLED_BACK"}