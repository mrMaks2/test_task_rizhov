from fastapi import APIRouter, Depends
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_db_session, get_redis_client

router = APIRouter(prefix="/health", tags=["health"])


@router.get("")
async def health(
    db: AsyncSession = Depends(get_db_session),
    redis=Depends(get_redis_client),
):
    await db.execute(text("SELECT 1"))
    pong = await redis.ping()
    return {"status": "ok", "redis": pong}
