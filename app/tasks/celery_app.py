from celery import Celery

from app.core.config import get_settings

settings = get_settings()

celery_app = Celery(
    "virtual_economy",
    broker=settings.celery_broker_url,
    backend=settings.celery_result_backend,
    include=["app.tasks.inventory_reset"],
)

celery_app.conf.timezone = "Europe/Moscow"
celery_app.conf.enable_utc = True
