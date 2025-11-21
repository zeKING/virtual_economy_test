from celery import Celery
from celery.schedules import crontab

from app.config import settings

celery = Celery(
    "app",
    broker=settings.CELERY_BROKER_URL,
    backend=settings.CELERY_BACKEND_URL

)

celery.conf.timezone = "Europe/Moscow"
celery.conf.enable_utc = False

celery.conf.imports = ('app.celery_tasks', )

celery.conf.beat_schedule = {
    "run-daily-task": {
        "task": "app.celery_tasks.clear_user_inventory_cache_task",
        "schedule": crontab(hour=8, minute=0)
    }
}
