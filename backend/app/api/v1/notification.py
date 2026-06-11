from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.core.database import get_db
from app.models.notification_config import NotificationConfig

router = APIRouter(prefix="/api/v1/settings/notification", tags=["notification"])


@router.get("/")
async def get_config(db: AsyncSession = Depends(get_db)):
    """获取钉钉通知配置"""
    stmt = select(NotificationConfig).where(NotificationConfig.channel == "dingtalk")
    result = await db.execute(stmt)
    config = result.scalar_one_or_none()
    if not config:
        config = NotificationConfig(channel="dingtalk")
        db.add(config)
        await db.commit()
        await db.refresh(config)
    return config.to_dict()


@router.put("/")
async def update_config(
    webhook_url: str = "",
    enabled: bool = False,
    severity_filter: str = "",
    db: AsyncSession = Depends(get_db)
):
    """更新钉钉通知配置"""
    stmt = select(NotificationConfig).where(NotificationConfig.channel == "dingtalk")
    result = await db.execute(stmt)
    config = result.scalar_one_or_none()
    if not config:
        config = NotificationConfig(channel="dingtalk")
        db.add(config)

    config.webhook_url = webhook_url
    config.enabled = enabled
    config.severity_filter = severity_filter
    await db.commit()
    await db.refresh(config)
    return config.to_dict()