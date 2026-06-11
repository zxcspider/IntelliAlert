import asyncio
from datetime import datetime, timedelta, timezone
from app.tasks.celery_app import celery_app
from app.services.report_generator import ReportGenerator
from app.services.notifier import notifier
from app.core.database import async_session
from app.models.report import Report


async def _save_report(report_type: str, content: str):
    """保存报告到数据库"""
    try:
        now = datetime.now(timezone.utc)
        if report_type == "daily":
            start_time = now - timedelta(hours=24)
            end_time = now
        else:
            start_time = now - timedelta(days=7)
            end_time = now

        async with async_session() as session:
            report = Report(
                report_type=report_type,
                title=f"告警{report_type} - {start_time.strftime('%Y-%m-%d %H:%M')} ~ {end_time.strftime('%Y-%m-%d %H:%M')}",
                content=content,
                start_time=start_time,
                end_time=end_time
            )
            session.add(report)
            await session.commit()
            print(f"✅ 报告已保存: {report_type}")
    except Exception as e:
        print(f"❌ 保存报告失败: {e}")


@celery_app.task(name="send_daily_report")
def send_daily_report_task():
    async def _run():
        generator = ReportGenerator()
        content = await generator.generate_daily_report()
        await notifier.send_report(content)
        await _save_report("daily", content)
    loop = asyncio.get_event_loop()
    loop.run_until_complete(_run())


@celery_app.task(name="send_weekly_report")
def send_weekly_report_task():
    async def _run():
        generator = ReportGenerator()
        content = await generator.generate_weekly_report()
        await notifier.send_report(content)
        await _save_report("weekly", content)
    loop = asyncio.get_event_loop()
    loop.run_until_complete(_run())