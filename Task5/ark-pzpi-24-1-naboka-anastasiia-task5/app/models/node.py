import enum
from sqlalchemy import Column, Integer, String, ForeignKey, Enum as SQLEnum
from sqlalchemy.orm import relationship
from app.core.database import Base

class NodeStatus(str, enum.Enum):
    OFFLINE = "OFFLINE"
    ONLINE = "ONLINE"
    STAGING = "STAGING"
    FAULT = "FAULT"

class RobotNode(Base):
    __tablename__ = "robot_nodes"

    id = Column(Integer, primary_key=True, index=True)
    node_uid = Column(String(50), unique=True, nullable=False, index=True)  # ROBOT-ESP32-01
    mac_address = Column(String(17), unique=True, nullable=False)
    status = Column(SQLEnum(NodeStatus), default=NodeStatus.OFFLINE)
    group_id = Column(Integer, ForeignKey("deployment_groups.id"), nullable=True)
    current_config_id = Column(Integer, ForeignKey("configurations.id"), nullable=True)

    group = relationship("DeploymentGroup", back_populates="nodes")
    current_config = relationship("Configuration")
    telemetry = relationship("TelemetryLog", back_populates="node")