from sqlalchemy.orm import Session
from app.models.telemetry import TelemetryLog
from app.models.node import RobotNode, NodeStatus
from app.models.deployment import Deployment, DeploymentStatus
from app.services.canary_service import CanaryDeploymentService

class TelemetryAnomalyDetector:
    CRITICAL_TEMP_THRESHOLD = 75.0  # Поріг відключення за температурою
    MIN_DISTANCE_SAFETY = 5.0       # Критична дистанція зіткнення (см)

    @staticmethod
    def process_telemetry(db: Session, node_uid: str, temperature: float, distance: float, error_code: str):
        node = db.query(RobotNode).filter(RobotNode.node_uid == node_uid).first()
        if not node:
            return {"status": "UNKNOWN_NODE", "action": "IGNORED"}

        # Шукаємо активне канареєчне розгортання для групи цього робота
        active_deployment = db.query(Deployment).filter(
            Deployment.target_group_id == node.group_id,
            Deployment.status.in_([DeploymentStatus.STAGED_CANARY, DeploymentStatus.EVALUATING])
        ).first()

        status_result = "OK"
        auto_rollback_triggered = False

        # Перевірка інваріантів безпеки
        if temperature > TelemetryAnomalyDetector.CRITICAL_TEMP_THRESHOLD:
            status_result = "CRITICAL_OVERHEAT"
            node.status = NodeStatus.FAULT
            auto_rollback_triggered = True
        elif error_code != "NONE":
            status_result = f"HARDWARE_ERROR_{error_code}"
            node.status = NodeStatus.FAULT
            auto_rollback_triggered = True
        else:
            if node.status == NodeStatus.STAGING:
                node.status = NodeStatus.ONLINE

        # Збереження запису телеметрії
        log_entry = TelemetryLog(
            node_id=node.id,
            deployment_id=active_deployment.id if active_deployment else None,
            temperature=temperature,
            distance=distance,
            error_code=error_code,
            status=status_result
        )
        db.add(log_entry)

        # Автоматичний відкат у разі аномалії
        if auto_rollback_triggered and active_deployment:
            CanaryDeploymentService.trigger_rollback(
                db=db,
                deployment_id=active_deployment.id,
                reason=f"Автоматична детекція аномалії: {status_result} на вузлі {node_uid}"
            )

        db.commit()
        return {
            "status": status_result,
            "rollback_triggered": auto_rollback_triggered,
            "node_status": node.status
        }