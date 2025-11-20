from fastapi import Depends, HTTPException, Request, status
from redis.asyncio import Redis
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.db import get_session
from app.core.redis import get_redis


async def get_db_session() -> AsyncSession: # type: ignore
    async for s in get_session():
        yield s


async def get_redis_client() -> Redis:
    return await get_redis()


async def rate_limiter(
    request: Request,
    redis: Redis = Depends(get_redis_client),
    limit: int = 10,
    window_seconds: int = 60,
):
    ip = request.client.host if request.client else "unknown"
    key = f"rl:{ip}:{request.url.path}"
    count = await redis.incr(key)
    if count == 1:
        await redis.expire(key, window_seconds)
    if count > limit:
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail="Слишком много запросов, попробуйте позже",
        )
