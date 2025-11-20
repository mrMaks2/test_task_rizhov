from fastapi import APIRouter, Depends
from redis.asyncio import Redis
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_db_session, get_redis_client
from app.services.analytics import get_popular_products

router = APIRouter(prefix="/analytics", tags=["analytics"])


@router.get("/popular-products")
async def popular_products_endpoint(
    db: AsyncSession = Depends(get_db_session),
    redis: Redis = Depends(get_redis_client),
):
    data = await get_popular_products(db, redis)
    return data
