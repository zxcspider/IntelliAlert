from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, desc
from app.core.database import get_db
from app.models.audit_log import AuditLog
from app.core.auth import get_current_user, get_admin_user
from typing import Optional

router = APIRouter(prefix="/api/v1/audit-logs", tags=["audit-logs"])

@router.get("/")
async def list_audit_logs(
    action: Optional[str] = Query(None),
    username: Optional[str] = Query(None),
    limit: int = Query(50, ge=1, le=200),
    offset: int = Query(0, ge=0),
    db: AsyncSession = Depends(get_db),
    current_user = Depends(get_admin_user)
):
    stmt = select(AuditLog).order_by(desc(AuditLog.created_at))
    if action:
        stmt = stmt.where(AuditLog.action == action)
    if username:
        stmt = stmt.where(AuditLog.username == username)
    stmt = stmt.offset(offset).limit(limit)
    result = await db.execute(stmt)
    logs = result.scalars().all()
    return {
        "total": len(logs),
        "logs": [log.to_dict() for log in logs]
    }
