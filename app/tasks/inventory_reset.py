import asyncio

from celery.schedules import crontab
from redis.asyncio import Redis

from app.core.config import get_settings
from app.tasks.celery_app import celery_app

settings = get_settings()


@celery_app.on_after_configure.connect
def setup_periodic_tasks(sender, **kwargs):
    """
    Регистрируем периодическую задачу:
    раз в день в 03:00 по UTC очищаем кэш инвентаря.
    """
    sender.add_periodic_task(
        crontab(hour=3, minute=0),
        reset_inventory_cache.s(),
        name="reset_inventory_cache_daily",
    )


@celery_app.task(ignore_result=True)
def reset_inventory_cache():
    """
    Синхронная Celery-задача, внутри которой запускаем асинхронный код
    по очистке ключей кэша инвентаря user:*:inventory.
    """

    async def _run():
        redis: Redis = Redis.from_url(settings.redis_url, decode_responses=True)
        try:
            # Удаляем все ключи вида user:*:inventory
            async for key in redis.scan_iter("user:*:inventory"):
                await redis.delete(key)
        finally:
            # Аккуратно закрываем соединение с Redis
            await redis.aclose()

    asyncio.run(_run())
