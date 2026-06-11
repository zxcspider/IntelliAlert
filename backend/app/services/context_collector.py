"""
上下文收集器 —— 为 AI 分析收集相关上下文信息
"""
from app.models.alert import StandardAlert
from app.models.event import AlertEvent
from app.services.es_storage import ElasticsearchStorage
from app.core.dependencies import get_es_client_sync
from datetime import datetime, timedelta, timezone
from sqlalchemy import select
from app.core.database import async_session
from app.models.knowledge import KnowledgeItem


class ContextCollector:
    """收集 AI 分析所需的上下文"""
    
    def __init__(self):
        self.es = None
    
    async def _get_es(self):
        if self.es is None:
            from app.core.dependencies import get_es_client
            self.es = await get_es_client()
        return self.es
    
    async def collect(self, event: AlertEvent) -> dict:
        """
        收集事件相关的上下文信息
        
        返回:
        {
            "history_alerts": [...],
            "cmdb_info": {...},
            "knowledge_items": [...]   # 新增：相似知识库条目
        }
        """
        history_alerts = await self._get_history_alerts(event)
        knowledge_items = await self._get_similar_knowledge(event)
        
        return {
            "history_alerts": history_alerts,
            "cmdb_info": self._get_cmdb_info(event),
            "knowledge_items": knowledge_items,
        }
    
    async def _get_similar_knowledge(self, event: AlertEvent) -> list:
        """从知识库中检索相似的历史条目"""
        try:
            async with async_session() as session:
                # 查询与当前事件名称相同或标签匹配的知识条目
                stmt = select(KnowledgeItem).where(
                    KnowledgeItem.name == event.name  # 同名告警
                ).order_by(KnowledgeItem.useful_count.desc()).limit(5)
                
                result = await session.execute(stmt)
                items = result.scalars().all()
                
                # 如果按名称找到的不足3条，补充按标签模糊匹配的条目
                if len(items) < 3:
                    # 提取关键标签用于检索
                    hostname = event.labels.get("hostname", "")
                    severity = event.severity
                    
                    # 使用包含标签的匹配（JSON 字段查询）
                    additional_stmt = select(KnowledgeItem).where(
                        KnowledgeItem.labels["hostname"].astext == hostname
                    ).order_by(KnowledgeItem.useful_count.desc()).limit(3)
                    
                    additional_result = await session.execute(additional_stmt)
                    additional_items = additional_result.scalars().all()
                    
                    # 合并并去重
                    existing_ids = {item.id for item in items}
                    for item in additional_items:
                        if item.id not in existing_ids:
                            items.append(item)
                            existing_ids.add(item.id)
                            if len(items) >= 3:
                                break
                
                # 最多取3条
                items = items[:3]
                
                return [
                    {
                        "id": item.id,
                        "name": item.name,
                        "root_cause": item.root_cause[:200] if item.root_cause else "",
                        "suggestion": item.suggestion[:200] if item.suggestion else "",
                        "summary": item.summary or "",
                        "useful_count": item.useful_count
                    }
                    for item in items
                ]
        except Exception as e:
            print(f"检索知识库失败: {e}")
            return []
    
    async def _get_history_alerts(self, event: AlertEvent) -> list:
        """从 ES 获取该主机近24小时的关联告警"""
        try:
            es = await self._get_es()
            
            hostname = event.labels.get("hostname", "")
            if not hostname:
                return []
            
            # 查询同一主机近24小时的告警
            end_time = datetime.now(timezone.utc)
            start_time = end_time - timedelta(hours=24)
            
            query = {
                "query": {
                    "bool": {
                        "must": [
                            {"term": {"labels.hostname": hostname}},
                            {"range": {"triggered_at": {
                                "gte": start_time.isoformat(),
                                "lte": end_time.isoformat()
                            }}}
                        ]
                    }
                },
                "sort": [{"triggered_at": "desc"}],
                "size": 20
            }
            
            from app.core.config import settings
            result = await es.search(
                index=f"{settings.raw_alerts_index_prefix}-*",
                body=query
            )
            
            return [hit["_source"] for hit in result["hits"]["hits"]]
            
        except Exception as e:
            print(f"查询历史告警失败: {e}")
            return []
    
    def _get_cmdb_info(self, event: AlertEvent) -> dict:
        """
        获取 CMDB/服务拓扑信息
        第一阶段可以先返回标签中的关键信息
        后续可以对接真实 CMDB
        """
        hostname = event.labels.get("hostname", "未知")
        instance = event.labels.get("instance", "未知")
        job = event.labels.get("job", "未知")
        
        return {
            "hostname": hostname,
            "instance": instance,
            "service": job,
            "source": event.source,
        }