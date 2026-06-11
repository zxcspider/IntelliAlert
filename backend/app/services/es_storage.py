from elasticsearch import AsyncElasticsearch
from app.models.alert import StandardAlert
from app.core.config import settings
from datetime import datetime
import json


class ElasticsearchStorage:
    """Elasticsearch 告警存储服务"""
    
    def __init__(self, es_client: AsyncElasticsearch):
        self.es = es_client
        self.index_prefix = settings.raw_alerts_index_prefix
    
    def _get_index_name(self, date: datetime = None) -> str:
        """获取按天滚动的索引名: raw_alerts-2024.05.20"""
        if date is None:
            date = datetime.utcnow()
        return f"{self.index_prefix}-{date.strftime('%Y.%m.%d')}"
    
    async def create_index_template(self):
        """创建索引模板 —— 确保每天新建的索引都有正确的映射"""
        template_name = f"{self.index_prefix}_template"
        
        template_body = {
            "index_patterns": [f"{self.index_prefix}-*"],
            "template": {
                "settings": {
                    "number_of_shards": 2,
                    "number_of_replicas": 1,
                    "refresh_interval": "5s"
                },
                "mappings": {
                    "properties": {
                        # 核心标识
                        "alert_id": {"type": "keyword"},
                        "fingerprint": {"type": "keyword"},
                        "source": {"type": "keyword"},
                        
                        # 告警信息
                        "name": {
                            "type": "text",
                            "fields": {"keyword": {"type": "keyword"}}
                        },
                        "severity": {"type": "keyword"},
                        "status": {"type": "keyword"},
                        "description": {"type": "text"},
                        "summary": {"type": "text"},
                        
                        # 指标
                        "value": {"type": "float"},
                        "metric": {"type": "keyword"},
                        
                        # 标签（支持动态字段和嵌套查询）
                        "labels": {
                            "type": "object",
                            "enabled": True
                        },
                        "annotations": {
                            "type": "object", 
                            "enabled": True
                        },
                        
                        # 时间
                        "triggered_at": {"type": "date"},
                        "received_at": {"type": "date"},
                        
                        # 原始数据（保留原始 JSON 以便追溯）
                        "raw_data": {"type": "text", "index": False}
                    }
                }
            }
        }
        
        await self.es.indices.put_index_template(
            name=template_name,
            body=template_body
        )
        print(f"索引模板 '{template_name}' 创建成功")
    
    async def store_alert(self, alert: StandardAlert) -> bool:
        """存储单条告警到 ES"""
        try:
            # 序列化告警对象
            alert_dict = json.loads(alert.model_dump_json())
            
            # 添加原始数据字段
            alert_dict['received_at'] = alert_dict.get('received_at') or datetime.utcnow().isoformat()
            
            # 写入 ES
            response = await self.es.index(
                index=self._get_index_name(alert.triggered_at),
                id=alert.alert_id,  # 使用 alert_id 作为文档 ID，实现幂等写入
                body=alert_dict,
                op_type='create'  # 如果文档已存在则抛出异常，避免重复写入
            )
            
            return response['result'] == 'created'
            
        except Exception as e:
            # 如果文档已存在（409 Conflict），不算错误
            if hasattr(e, 'status_code') and e.status_code == 409:
                return True
            print(f"存储告警失败: {e}")
            return False
    
    async def store_alerts_batch(self, alerts: list[StandardAlert]) -> dict:
        """批量存储告警"""
        success_count = 0
        fail_count = 0
        
        for alert in alerts:
            success = await self.store_alert(alert)
            if success:
                success_count += 1
            else:
                fail_count += 1
        
        return {"success": success_count, "failed": fail_count}
    
    async def search_alerts(
        self,
        source: str = None,
        severity: str = None,
        start_time: str = None,
        end_time: str = None,
        size: int = 100
    ) -> list:
        """搜索告警"""
        must_conditions = []
        
        if source:
            must_conditions.append({"term": {"source": source}})
        if severity:
            must_conditions.append({"term": {"severity": severity}})
        if start_time or end_time:
            time_range = {}
            if start_time:
                time_range["gte"] = start_time
            if end_time:
                time_range["lte"] = end_time
            must_conditions.append({"range": {"triggered_at": time_range}})
        
        query = {
            "query": {"bool": {"must": must_conditions}} if must_conditions else {"match_all": {}},
            "sort": [{"triggered_at": {"order": "desc"}}],
            "size": size
        }
        
        result = await self.es.search(
            index=f"{self.index_prefix}-*",
            body=query
        )
        
        return [hit["_source"] for hit in result["hits"]["hits"]]