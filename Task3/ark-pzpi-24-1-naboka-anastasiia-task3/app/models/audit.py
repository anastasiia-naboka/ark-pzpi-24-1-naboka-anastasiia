from datetime import datetime
from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Text
from app.core.database import Base

class AuditLog(Base):
    __tablename__ = "audit_logs"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    action = Column(String(100), nullable=False, index=True)  # наприклад, CANARY_START, ROLLBACK, BACKUP_CREATED
    details = Column(Text, nullable=True)                     # JSON або текстовий опис операції
    timestamp = Column(DateTime, default=datetime.utcnow, nullable=False)