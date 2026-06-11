from app.tasks.celery_app import celery_app
from app.models.alert import StandardAlert
from app.services.event_manager import EventManager
from app.core.dependencies import get_redis_client_sync
import asyncio


async def _process_alert_async(alert_dict: dict):
    """异步处理告警的核心逻辑"""
    from app.core.dependencies import get_redis_client
    from app.tasks.analyze_event import analyze_event
    
    alert = StandardAlert(**alert_dict)
    redis_client = await get_redis_client()
    manager = EventManager(redis_client)
    result = await manager.process_alert(alert)
    
    # ✅ 新增：触发 AI 分析
    event_id = result.get("event_id")
    if event_id:
        analyze_event.delay(event_id)
    
    return result


@celery_app.task(name="process_alert")
def process_alert(alert_dict: dict):
    """处理告警的 Celery 任务"""
    try:
        loop = asyncio.get_event_loop()
        result = loop.run_until_complete(_process_alert_async(alert_dict))
        return result
    except Exception as e:
        return {"status": "error", "error": str(e)}