from datetime import datetime
import enum
from sqlalchemy import Column, Integer, ForeignKey, DateTime, Enum as SQLEnum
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
    initiated_by = Column(Integer, ForeignKey("users.id"), nullable=True)
    status = Column(SQLEnum(DeploymentStatus), default=DeploymentStatus.PENDING)
    created_at = Column(DateTime, default=datetime.utcnow)

    config = relationship("Configuration")
    target_group = relationship("DeploymentGroup")
    initiator = relationship("User", back_populates="deployments")
    telemetry_logs = relationship("TelemetryLog", back_populates="deployment")