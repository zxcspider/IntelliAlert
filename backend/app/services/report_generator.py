from datetime import datetime, timedelta, timezone
from sqlalchemy import select, func, desc
from app.core.database import async_session
from app.models.event import AlertEvent
from app.models.analysis import AIAnalysisResult

class ReportGenerator:

    async def generate_daily_report(self) -> str:
        """生成过去24小时告警日报"""
        now = datetime.now(timezone.utc)
        start = now - timedelta(hours=24)
        return await self._generate_report(start, now, "日报")

    async def generate_weekly_report(self) -> str:
        """生成过去7天告警周报"""
        now = datetime.now(timezone.utc)
        start = now - timedelta(days=7)
        return await self._generate_report(start, now, "周报")

    async def _generate_report(self, start: datetime, end: datetime, title: str) -> str:
        async with async_session() as session:
            # 查询时间范围内的事件
            stmt = select(AlertEvent).where(
                AlertEvent.last_triggered_at >= start,
                AlertEvent.last_triggered_at < end
            ).order_by(desc(AlertEvent.alert_count))
            result = await session.execute(stmt)
            events = result.scalars().all()

            total = len(events)
            critical = sum(1 for e in events if e.severity == "critical")
            warning = sum(1 for e in events if e.severity == "warning")
            info = total - critical - warning

            # Top 5 频繁事件
            top_events = sorted(events, key=lambda e: e.alert_count, reverse=True)[:5]
            top_lines = []
            for event in top_events:
                # 查询该事件最新的AI分析摘要
                analysis_stmt = select(AIAnalysisResult).where(
                    AIAnalysisResult.event_id == event.id
                ).order_by(desc(AIAnalysisResult.created_at)).limit(1)
                analysis_result = await session.execute(analysis_stmt)
                analysis = analysis_result.scalar_one_or_none()
                summary = analysis.summary if analysis else "暂无分析"
                top_lines.append(
                    f"- **{event.name}** ({event.severity})：出现 {event.alert_count} 次，AI 摘要：{summary}"
                )

            # 构建 Markdown
            markdown = f"""## 📊 告警{title}报告

**统计周期**：{start.strftime('%Y-%m-%d %H:%M')} ~ {end.strftime('%Y-%m-%d %H:%M')}

### 概览
- 总告警事件：{total}
- 🔴 Critical：{critical}
- 🟠 Warning：{warning}
- 🔵 Info：{info}

### 🔥 Top 5 频繁事件
{chr(10).join(top_lines) if top_lines else '无告警事件'}

---
*由 IntelliAlert 自动生成*
"""
            return markdown