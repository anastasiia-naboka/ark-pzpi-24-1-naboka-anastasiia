import enum
from datetime import datetime
from sqlalchemy import Column, Integer, DateTime, ForeignKey, Enum as SQLEnum
from sqlalchemy.orm import relationship
from app.core.database import Base

class DeploymentStatus(str, enum.Enum):
    PENDING = "PENDING"
    STAGED_CANARY = "STAGED_CANARY"
    EVALUATING = "EVALUATING"
    PROMOTED = "PROMOTED"
    ROLLED_BACK = "ROLLED_BACK"

class Deployment(Base):
    __tablename__ = "deployments"

    id = Column(Integer, primary_key=True, index=True)
    config_id = Column(Integer, ForeignKey("configurations.id"), nullable=False)
    target_group_id = Column(Integer, ForeignKey("deployment_groups.id"), nullable=False)
    status = Column(SQLEnum(DeploymentStatus), default=DeploymentStatus.PENDING)
    created_at = Column(DateTime, default=datetime.utcnow)

    config = relationship("Configuration", back_populates="deployments")
    target_group = relationship("DeploymentGroup", back_populates="deployments")
    telemetry_logs = relationship("TelemetryLog", back_populates="deployment")