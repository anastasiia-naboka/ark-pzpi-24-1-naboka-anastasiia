from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.security import require_admin
from app.models.user import User
from app.models.audit import AuditLog
from app.services.backup_service import BackupService

router = APIRouter(prefix="/api/v1/admin", tags=["Administration"])

@router.get("/backup")
def export_backup(admin: User = Depends(require_admin), db: Session = Depends(get_db)):
    """Доступно тільки користувачам із роллю ADMIN"""
    return BackupService.create_backup_data(db, admin.id)

@router.get("/audit-logs")
def view_audit_logs(limit: int = 50, admin: User = Depends(require_admin), db: Session = Depends(get_db)):
    """Перегляд журналу системних подій (Audit Trail)"""
    logs = db.query(AuditLog).order_by(AuditLog.timestamp.desc()).limit(limit).all()
    return logs