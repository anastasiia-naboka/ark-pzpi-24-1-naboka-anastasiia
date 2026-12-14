import json
from datetime import datetime
from sqlalchemy.orm import Session
from app.models.configuration import Configuration
from app.models.group import DeploymentGroup
from app.models.node import RobotNode
from app.models.audit import AuditLog

class BackupService:

    @staticmethod
    def create_backup_data(db: Session, user_id: int) -> dict:
        configs = db.query(Configuration).all()
        groups = db.query(DeploymentGroup).all()
        nodes = db.query(RobotNode).all()

        backup = {
            "version": "1.0",
            "created_at": datetime.utcnow().isoformat(),
            "configurations": [
                {
                    "version": c.version,
                    "parameters": c.parameters,
                    "checksum_sha256": c.checksum_sha256
                } for c in configs
            ],
            "groups": [
                {"name": g.name, "description": g.description} for g in groups
            ],
            "nodes": [
                {
                    "node_uid": n.node_uid,
                    "mac_address": n.mac_address,
                    "status": n.status.value if hasattr(n.status, 'value') else n.status
                } for n in nodes
            ]
        }

        audit = AuditLog(
            user_id=user_id,
            action="BACKUP_CREATED",
            details=f"Створено резервну копію: {len(configs)} конфігурацій, {len(nodes)} вузлів"
        )
        db.add(audit)
        db.commit()
        return backup