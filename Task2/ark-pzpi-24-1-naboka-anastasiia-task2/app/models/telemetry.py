from datetime import datetime
from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from app.core.database import Base

class TelemetryLog(Base):
    __tablename__ = "telemetry_logs"

    id = Column(Integer, primary_key=True, index=True)
    node_id = Column(Integer, ForeignKey("robot_nodes.id"), nullable=False)
    deployment_id = Column(Integer, ForeignKey("deployments.id"), nullable=True)
    temperature = Column(Float, nullable=False)
    distance = Column(Float, nullable=False)
    error_code = Column(String(50), default="NONE")
    status = Column(String(30), default="OK")  # "OK", "CRITICAL_TEMP", "ROLLBACK_TRIGGERED"
    timestamp = Column(DateTime, default=datetime.utcnow)

    node = relationship("RobotNode", back_populates="telemetry")
    deployment = relationship("Deployment", back_populates="telemetry_logs")