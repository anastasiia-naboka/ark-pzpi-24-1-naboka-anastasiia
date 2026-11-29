from datetime import datetime
from sqlalchemy.orm import Session
from fastapi import HTTPException
from app.models.deployment import Deployment, DeploymentStatus
from app.models.configuration import Configuration
from app.models.node import RobotNode, NodeStatus
from app.models.audit import AuditLog

class CanaryDeploymentService:

    @staticmethod
    def start_canary(db: Session, config_id: int, group_id: int, user_id: int) -> Deployment:
        config = db.query(Configuration).filter(Configuration.id == config_id).first()
        if not config:
            raise HTTPException(status_code=404, detail="Конфігурацію не знайдено")

        # Обираємо перший активний вузол у групі як тестову канарейку
        canary_node = db.query(RobotNode).filter(
            RobotNode.group_id == group_id,
            RobotNode.status != NodeStatus.FAULT
        ).first()

        if not canary_node:
            raise HTTPException(status_code=400, detail="У вказаній групі немає доступних вузлів для тестування")

        # Створюємо реліз у стані STAGED_CANARY
        deployment = Deployment(
            config_id=config_id,
            target_group_id=group_id,
            status=DeploymentStatus.STAGED_CANARY,
            created_at=datetime.utcnow()
        )
        db.add(deployment)
        db.flush()

        # Призначаємо конфігурацію тільки тестовій канарейці
        canary_node.current_config_id = config_id
        canary_node.status = NodeStatus.STAGING

        # Фіксуємо подію в журналі аудиту
        audit = AuditLog(
            user_id=user_id,
            action="CANARY_DEPLOYMENT_START",
            details=f"Запущено розгортання config_id={config_id} на канарейку node_uid={canary_node.node_uid}"
        )
        db.add(audit)
        db.commit()
        db.refresh(deployment)
        return deployment

    @staticmethod
    def promote_release(db: Session, deployment_id: int, user_id: int) -> Deployment:
        deployment = db.query(Deployment).filter(Deployment.id == deployment_id).first()
        if not deployment:
            raise HTTPException(status_code=404, detail="Реліз не знайдено")

        if deployment.status != DeploymentStatus.STAGED_CANARY and deployment.status != DeploymentStatus.EVALUATING:
            raise HTTPException(status_code=400, detail=f"Неможливо тиражувати реліз у статусі {deployment.status}")

        # Оновлюємо статус релізу
        deployment.status = DeploymentStatus.PROMOTED

        # Тиражуємо нову конфігурацію на ВСІ вузли групи
        nodes = db.query(RobotNode).filter(RobotNode.group_id == deployment.target_group_id).all()
        for node in nodes:
            node.current_config_id = deployment.config_id
            node.status = NodeStatus.ONLINE

        audit = AuditLog(
            user_id=user_id,
            action="RELEASE_PROMOTED",
            details=f"Реліз deployment_id={deployment_id} успішно тиражовано на всі вузли групи {deployment.target_group_id}"
        )
        db.add(audit)
        db.commit()
        db.refresh(deployment)
        return deployment

    @staticmethod
    def trigger_rollback(db: Session, deployment_id: int, reason: str, user_id: Optional[int] = None) -> Deployment:
        deployment = db.query(Deployment).filter(Deployment.id == deployment_id).first()
        if not deployment:
            raise HTTPException(status_code=404, detail="Реліз не знайдено")

        deployment.status = DeploymentStatus.ROLLED_BACK

        # Переводимо тестові вузли в безпечний стан
        staged_nodes = db.query(RobotNode).filter(
            RobotNode.group_id == deployment.target_group_id,
            RobotNode.current_config_id == deployment.config_id
        ).all()

        for node in staged_nodes:
            node.status = NodeStatus.FAULT

        audit = AuditLog(
            user_id=user_id,
            action="RELEASE_ROLLED_BACK",
            details=f"Аварійний відкат deployment_id={deployment_id}. Причина: {reason}"
        )
        db.add(audit)
        db.commit()
        db.refresh(deployment)
        return deployment