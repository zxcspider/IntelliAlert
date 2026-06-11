from fastapi import APIRouter, Depends, Request, HTTPException
from elasticsearch import AsyncElasticsearch
from app.core.dependencies import get_es_client
from app.services.alert_ingress import normalize_prometheus_alerts
from app.services.es_storage import ElasticsearchStorage
from app.tasks.process_alert import process_alert
import logging

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api/v1/alerts", tags=["alerts"])


@router.post("/prometheus", status_code=200)
async def receive_prometheus_alerts(
    request: Request,
    es_client: AsyncElasticsearch = Depends(get_es_client)
):
    try:
        webhook_data = await request.json()
        standard_alerts = normalize_prometheus_alerts(webhook_data)
        if not standard_alerts:
            return {"status": "ok", "message": "没有需要处理的告警", "count": 0}

        storage = ElasticsearchStorage(es_client)
        await storage.store_alerts_batch(standard_alerts)

        task_ids = []
        for alert in standard_alerts:
            alert_dict = alert.model_dump()
            alert_dict['triggered_at'] = alert_dict['triggered_at'].isoformat()
            alert_dict['received_at'] = alert_dict['received_at'].isoformat()
            task = process_alert.delay(alert_dict)
            task_ids.append(task.id)

        return {
            "status": "ok",
            "message": "告警已接收，正在异步处理",
            "count": len(standard_alerts),
            "task_ids": task_ids
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/search")
async def search_alerts(
    source: str = None, severity: str = None,
    start_time: str = None, end_time: str = None,
    size: int = 100,
    es_client: AsyncElasticsearch = Depends(get_es_client)
):
    storage = ElasticsearchStorage(es_client)
    return await storage.search_alerts(source, severity, start_time, end_time, size)