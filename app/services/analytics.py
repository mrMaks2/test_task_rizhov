from sqlalchemy.ext.asyncio import AsyncSession

from app.repositories.products import ProductRepository
from app.repositories.transactions import TransactionRepository
from app.services.cache import cache_popular_products, get_cached_popular_products


async def get_popular_products(
    session: AsyncSession,
    redis,
    limit: int = 5,
):
    cached = await get_cached_popular_products(redis)
    if cached is not None:
        return cached

    tx_repo = TransactionRepository(session)
    prod_repo = ProductRepository(session)

    rows = await tx_repo.get_popular_products_last_7_days(limit=limit)
    result: list[dict] = []

    product_ids = [product_id for product_id, _ in rows if product_id is not None]
    products = await prod_repo.get_by_ids(product_ids)
    product_map = {p.id: p for p in products}

    for product_id, cnt in rows:
        if product_id is None:
            continue
        product = product_map.get(product_id)
        if not product:
            continue
        result.append(
            {
                "product_id": product.id,
                "name": product.name,
                "price": product.price,
                "type": product.type.value,
                "purchases": int(cnt),
            }
        )

    await cache_popular_products(redis, result)
    return result
