import httpx
from sqlalchemy import select
from app.core.database import async_session
from app.models.notification_config import NotificationConfig


class DingTalkNotifier:
    """钉钉群机器人通知（动态读取数据库配置）"""

    async def _get_config(self):
        async with async_session() as session:
            stmt = select(NotificationConfig).where(NotificationConfig.channel == "dingtalk")
            result = await session.execute(stmt)
            return result.scalar_one_or_none()

    async def send_analysis_result(self, event: dict, analysis: dict) -> bool:
        config = await self._get_config()
        if not config or not config.enabled or not config.webhook_url:
            return False

        # 可选的严重级别过滤
        if config.severity_filter:
            allowed = [s.strip() for s in config.severity_filter.split(",") if s.strip()]
            if allowed and event.get("severity", "") not in allowed:
                return False

        severity = event.get("severity", "info")
        severity_color = {
            "critical": "#FF0000",
            "warning": "#FFA500",
            "info": "#0000FF"
        }.get(severity, "#000000")

        markdown_text = f"""## 🚨 智能告警分析报告

**告警名称**: {event.get('name', '未知')}  
**严重级别**: <font color={severity_color}>{severity}</font>  
**告警次数**: {event.get('alert_count', 0)}  
**状态**: {event.get('status', 'unknown')}  
**来源**: {event.get('source', 'unknown')}  

---

### 📋 总结
{analysis.get('summary', '暂无')}

### 🔍 根因分析
{analysis.get('root_cause', '暂无')}

### 💡 处理建议
{analysis.get('suggestion', '暂无')}

---

**分析模型**: {analysis.get('model_used', '')}  
**Token消耗**: {analysis.get('tokens_used', 0)}  
**分析时间**: {analysis.get('created_at', '')}

[查看详情](http://localhost:3000/events/{event.get('id')})
"""

        payload = {
            "msgtype": "markdown",
            "markdown": {
                "title": f"告警分析 - {event.get('name', '')}",
                "text": markdown_text
            }
        }

        async with httpx.AsyncClient() as client:
            try:
                resp = await client.post(config.webhook_url, json=payload, timeout=10)
                return resp.status_code == 200
            except Exception as e:
                print(f"钉钉通知发送失败: {e}")
                return False

    async def send_report(self, markdown_text: str) -> bool:
        """发送通用 Markdown 报告到钉钉群（日报/周报）"""
        config = await self._get_config()
        if not config or not config.enabled or not config.webhook_url:
            return False

        payload = {
            "msgtype": "markdown",
            "markdown": {
                "title": "告警统计报告",
                "text": markdown_text
            }
        }

        async with httpx.AsyncClient() as client:
            try:
                resp = await client.post(config.webhook_url, json=payload, timeout=10)
                return resp.status_code == 200
            except Exception as e:
                print(f"钉钉报告发送失败: {e}")
                return False


notifier = DingTalkNotifier()