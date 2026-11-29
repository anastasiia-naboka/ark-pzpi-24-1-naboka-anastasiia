from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.core.database import engine, Base
import app.models  # Реєстрація всіх сутностей ORM
from app.api import configurations, nodes, deployments, telemetry

# Створення таблиць БД SQLite за відсутності
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Educational Robot Fleet Staged Deployment API",
    description="Web API для керування поетапним розгортанням конфігурацій парку навчальних роботів",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Підключення роутерів
app.include_router(configurations.router)
app.include_router(nodes.router)
app.include_router(deployments.router)
app.include_router(telemetry.router)

@app.get("/", tags=["Health"])
def health_check():
    return {"status": "ONLINE", "system": "Fleet Deployment Management API"}