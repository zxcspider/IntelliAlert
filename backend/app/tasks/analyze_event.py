"""
AI 分析异步任务
"""
import json
import redis as sync_redis
from app.tasks.celery_app import celery_app
from app.models.event import AlertEvent
from app.models.analysis import AIAnalysisResult
from app.services.ai_analyzer import AIAnalyzer
from app.services.notifier import notifier as ding_notifier
from app.core.database import async_session
from app.core.config import settings
from sqlalchemy import select
import asyncio


async def _analyze_event_async(event_id: int):
    """异步分析告警事件"""
    if not settings.ai_analysis_enabled:
        return {"status": "disabled", "event_id": event_id}

    # 1. 获取事件
    async with async_session() as session:
        stmt = select(AlertEvent).where(AlertEvent.id == event_id)
        result = await session.execute(stmt)
        event = result.scalar_one_or_none()

        if not event:
            return {"status": "error", "message": "事件不存在", "event_id": event_id}

    # 2. 调用 AI 分析
    analyzer = AIAnalyzer()
    analysis = await analyzer.analyze_event(event)

    # 3. 发送钉钉通知
    event_dict = {
        "id": event.id,
        "name": event.name,
        "severity": event.severity,
        "alert_count": event.alert_count,
        "status": event.status,
        "source": event.source,
    }
    await ding_notifier.send_analysis_result(event_dict, analysis.to_dict())

    # 4. Redis 发布 WebSocket 消息
    try:
        r = sync_redis.Redis.from_url(settings.redis_url, decode_responses=True)
        message = json.dumps({
            "type": "analysis_complete",
            "event_id": event_id,
            "analysis": analysis.to_dict()
        })
        r.publish("ai_analysis_channel", message)
        r.close()
    except Exception as e:
        print(f"WebSocket 通知失败: {e}")

    return {
        "status": "success",
        "event_id": event_id,
        "analysis_id": analysis.id
    }


@celery_app.task(name="analyze_event")
def analyze_event(event_id: int):
    """AI 分析告警事件的 Celery 任务"""
    try:
        loop = asyncio.get_event_loop()
        result = loop.run_until_complete(_analyze_event_async(event_id))
        return result
    except Exception as e:
        return {"status": "error", "error": str(e), "event_id": event_id}