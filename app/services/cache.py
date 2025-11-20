import json
from redis.asyncio import Redis
from app.core.config import get_settings

settings = get_settings()


def inventory_cache_key(user_id: int) -> str:
    return f"user:{user_id}:inventory"


def popular_products_cache_key() -> str:
    return "analytics:popular_products:last7d"


async def cache_inventory(redis: Redis, user_id: int, data: list[dict]) -> None:
    key = inventory_cache_key(user_id)
    await redis.set(key, json.dumps(data), ex=settings.inventory_ttl_seconds)


async def get_cached_inventory(redis: Redis, user_id: int) -> list[dict] | None:
    key = inventory_cache_key(user_id)
    raw = await redis.get(key)
    if raw is None:
        return None
    return json.loads(raw)


async def invalidate_inventory(redis: Redis, user_id: int) -> None:
    await redis.delete(inventory_cache_key(user_id))


async def cache_popular_products(redis: Redis, data: list[dict]) -> None:
    await redis.set(
        popular_products_cache_key(),
        json.dumps(data),
        ex=settings.popular_products_ttl_seconds,
    )


async def get_cached_popular_products(redis: Redis) -> list[dict] | None:
    raw = await redis.get(popular_products_cache_key())
    if raw is None:
        return None
    return json.loads(raw)
