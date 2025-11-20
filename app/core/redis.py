from redis.asyncio import Redis

from app.core.config import get_settings

_settings = get_settings()
_redis: Redis | None = None


async def get_redis() -> Redis:
    global _redis
    if _redis is None:
        _redis = Redis.from_url(_settings.redis_url, decode_responses=True)
    return _redis
