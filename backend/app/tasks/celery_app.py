from celery import Celery
from celery.schedules import crontab
from app.core.config import settings

# 创建 Celery 应用
celery_app = Celery(
    "intellialert",
    broker=settings.redis_url,
    backend=settings.redis_url,
    include=["app.tasks.process_alert", "app.tasks.analyze_event", "app.tasks.report"]
)

# 配置
celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="Asia/Shanghai",
    enable_utc=True,
    task_track_started=True,
    task_time_limit=300,
    task_soft_time_limit=240,
    beat_schedule={
        'send-daily-report': {
            'task': 'send_daily_report',
            'schedule': crontab(hour=9, minute=0),
        },
        'send-weekly-report': {
            'task': 'send_weekly_report',
            'schedule': crontab(hour=9, minute=0, day_of_week=1),
        },
    },
)