from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.core.database import engine, Base

from app.models.user import User
from app.models.group import DeploymentGroup
from app.models.configuration import Configuration
from app.models.node import RobotNode
from app.models.deployment import Deployment
from app.models.telemetry import TelemetryLog
from app.models.audit import AuditLog
from app.api import auth, admin, configurations, nodes, deployments, telemetry
from app.core.seed import seed_initial_data

Base.metadata.create_all(bind=engine)
seed_initial_data()

app = FastAPI(
    title="Robot Fleet Staged Deployment API & Admin Core",
    description="Система керування поетапним розгортанням конфігурацій парку навчальних роботів (ЛР №5)",
    version="1.1.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(admin.router)
app.include_router(configurations.router)
app.include_router(nodes.router)
app.include_router(deployments.router)
app.include_router(telemetry.router)

@app.get("/", tags=["Health"])
def health_check():
    return {
        "status": "ONLINE",
        "system": "Robot Fleet Staged Deployment Platform",
        "version": "1.1.0"
    }