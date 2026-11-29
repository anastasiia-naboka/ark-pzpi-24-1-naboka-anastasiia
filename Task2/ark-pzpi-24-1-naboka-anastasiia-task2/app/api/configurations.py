import json
import hashlib
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.models.configuration import Configuration
from app.schemas.configuration import ConfigCreate, ConfigResponse

router = APIRouter(prefix="/api/v1/configurations", tags=["Configurations"])


@router.post("", response_model=ConfigResponse)
def create_configuration(config_in: ConfigCreate, db: Session = Depends(get_db)):
    existing = db.query(Configuration).filter(Configuration.version == config_in.version).first()
    if existing:
        raise HTTPException(status_code=400, detail="Configuration version already exists")

    param_str = json.dumps(config_in.parameters, sort_keys=True)
    checksum = hashlib.sha256(param_str.encode()).hexdigest()

    config = Configuration(
        version=config_in.version,
        parameters=param_str,
        checksum_sha256=checksum
    )
    db.add(config)
    db.commit()
    db.refresh(config)
    return config


@router.get("", response_model=list[ConfigResponse])
def get_configurations(db: Session = Depends(get_db)):
    return db.query(Configuration).all()