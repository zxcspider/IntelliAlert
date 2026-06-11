import asyncio
from app.models.alert import StandardAlert
from app.models.event import AlertEvent
from app.core.database import async_session
from sqlalchemy import select
from redis.asyncio import Redis
from datetime import datetime, timedelta, timezone


class EventManager:
    """告警事件管理器 —— 负责去重和聚合"""
    
    AGGREGATION_WINDOW_MINUTES = 10
    EVENT_CACHE_PREFIX = "event:"
    EVENT_LOCK_PREFIX = "event_lock:"
    
    def __init__(self, redis_client: Redis):
        self.redis = redis_client
    
    async def process_alert(self, alert: StandardAlert) -> dict:
        """处理一条告警：静默检查 → 去重 → 聚合"""
        fingerprint = alert.fingerprint
        
        # ========== 新增：静默检查 ==========
        from app.services.silence_engine import silence_engine
        if await silence_engine.is_silenced(alert):
            return {"status": "silenced", "fingerprint": fingerprint}
        
        cache_key = f"{self.EVENT_CACHE_PREFIX}{fingerprint}"
        lock_key = f"{self.EVENT_LOCK_PREFIX}{fingerprint}"
        
        lock_acquired = await self.redis.setnx(lock_key, "1")
        if not lock_acquired:
            await asyncio.sleep(0.1)
            return {"status": "retry", "fingerprint": fingerprint}
        
        try:
            await self.redis.expire(lock_key, 5)
            cached_event_id = await self.redis.get(cache_key)
            
            if cached_event_id:
                event_id = int(cached_event_id)
                await self._update_event(event_id, alert)
                return {"status": "updated", "event_id": event_id, "fingerprint": fingerprint}
            else:
                existing_event = await self._find_active_event(fingerprint)
                
                if existing_event:
                    await self._update_event(existing_event.id, alert)
                    await self.redis.setex(cache_key, 3600, str(existing_event.id))
                    return {"status": "updated", "event_id": existing_event.id, "fingerprint": fingerprint}
                else:
                    event = await self._create_event(alert)
                    await self.redis.setex(cache_key, 3600, str(event.id))
                    return {"status": "created", "event_id": event.id, "fingerprint": fingerprint}
        finally:
            await self.redis.delete(lock_key)
    
    async def _find_active_event(self, fingerprint: str):
        async with async_session() as session:
            window_start = datetime.now(timezone.utc) - timedelta(minutes=self.AGGREGATION_WINDOW_MINUTES)
            stmt = select(AlertEvent).where(
                AlertEvent.fingerprint == fingerprint,
                AlertEvent.last_triggered_at >= window_start
            ).order_by(AlertEvent.last_triggered_at.desc()).limit(1)
            result = await session.execute(stmt)
            return result.scalar_one_or_none()
    
    async def _create_event(self, alert: StandardAlert) -> AlertEvent:
        async with async_session() as session:
            event = AlertEvent(
                fingerprint=alert.fingerprint,
                name=alert.name,
                source=alert.source,
                severity=alert.severity,
                status="active",
                description=alert.description,
                alert_count=1,
                first_alert_id=alert.alert_id,
                last_alert_id=alert.alert_id,
                labels=alert.labels,
                first_triggered_at=alert.triggered_at,
                last_triggered_at=alert.triggered_at,
            )
            session.add(event)
            await session.commit()
            await session.refresh(event)
            return event
    
    async def _update_event(self, event_id: int, alert: StandardAlert):
        async with async_session() as session:
            stmt = select(AlertEvent).where(AlertEvent.id == event_id)
            result = await session.execute(stmt)
            event = result.scalar_one_or_none()
            
            if event:
                event.alert_count += 1
                event.last_alert_id = alert.alert_id
                event.last_triggered_at = alert.triggered_at
                event.description = alert.description
                event.updated_at = datetime.now(timezone.utc)
                if alert.status == "firing" and event.status == "resolved":
                    event.status = "active"
                await session.commit()