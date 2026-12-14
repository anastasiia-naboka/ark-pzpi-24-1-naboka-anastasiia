from sqlalchemy import Column, Integer, String
from sqlalchemy.orm import relationship
from app.core.database import Base

class DeploymentGroup(Base):
    __tablename__ = "deployment_groups"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(50), unique=True, nullable=False)  # CANARY_TEST, MAIN_FLEET
    description = Column(String(255), nullable=True)

    nodes = relationship("RobotNode", back_populates="group")
    deployments = relationship("Deployment", back_populates="target_group")