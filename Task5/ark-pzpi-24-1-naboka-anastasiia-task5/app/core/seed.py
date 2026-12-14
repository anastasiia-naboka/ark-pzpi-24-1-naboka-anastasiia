from app.core.database import SessionLocal
from app.core.security import get_password_hash
from app.models.user import User, UserRole
from app.models.group import DeploymentGroup
from app.models.node import RobotNode, NodeStatus


def seed_initial_data() -> None:
    db = SessionLocal()
    try:
        # 1. Адміністратор та оператор за замовчуванням
        if not db.query(User).filter(User.username == "admin").first():
            db.add(User(
                username="admin",
                email="admin@nure.ua",
                hashed_password=get_password_hash("admin123"),
                role=UserRole.ADMIN,
            ))
        if not db.query(User).filter(User.username == "operator").first():
            db.add(User(
                username="operator",
                email="operator@nure.ua",
                hashed_password=get_password_hash("operator123"),
                role=UserRole.OPERATOR,
            ))
        db.flush()

        # 2. Групи розгортання
        canary_group = db.query(DeploymentGroup).filter(DeploymentGroup.name == "CANARY_TEST").first()
        if not canary_group:
            canary_group = DeploymentGroup(
                name="CANARY_TEST",
                description="Тестова група канареєчних вузлів",
            )
            db.add(canary_group)

        if not db.query(DeploymentGroup).filter(DeploymentGroup.name == "MAIN_FLEET").first():
            db.add(DeploymentGroup(
                name="MAIN_FLEET",
                description="Основний парк навчальних роботів",
            ))
        db.flush()

        # 3. Тестовий вузол ESP32 для Wokwi
        if not db.query(RobotNode).filter(RobotNode.node_uid == "ROBOT-ESP32-01").first():
            db.add(RobotNode(
                node_uid="ROBOT-ESP32-01",
                mac_address="24:6F:28:AB:CD:EF",
                status=NodeStatus.ONLINE,
                group_id=canary_group.id,
            ))

        db.commit()
    finally:
        db.close()