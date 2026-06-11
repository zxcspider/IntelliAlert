from app.core.database import async_session
from app.models.audit_log import AuditLog
from app.models.user import User
from datetime import datetime, timezone


async def create_audit_log(
    user: User,
    action: str,
    resource_type: str = "",
    resource_id: str = "",
    detail: str = ""
):
    """创建审计日志"""
    try:
        async with async_session() as session:
            log = AuditLog(
                user_id=user.id,
                username=user.username,
                action=action,
                resource_type=resource_type,
                resource_id=resource_id,
                detail=detail,
                created_at=datetime.now(timezone.utc)
            )
            session.add(log)
            await session.commit()
    except Exception as e:
        print(f"写入审计日志失败: {e}")