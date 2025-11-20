from fastapi import APIRouter, Depends, Query, HTTPException, status
from redis.asyncio import Redis
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_db_session, get_redis_client, rate_limiter, get_redis
from app.models.product import Product
from app.repositories.products import ProductRepository
from app.schemas.inventory import InventoryItemOut
from app.schemas.product import ProductCreate, ProductOut
from app.services.economy import purchase_product, use_consumable
from app.repositories.idempotency import IdempotencyRepository

router = APIRouter(prefix="/products", tags=["products"])


@router.post("/", response_model=ProductOut)
async def create_product(
    product_data: ProductCreate,
    db: AsyncSession = Depends(get_db_session),
    redis: Redis = Depends(get_redis),
    idempotency_repo: IdempotencyRepository = Depends()
):
    # Проверка идемпотентности для создания продукта
    idempotency_key = f"create_product_{product_data.name}"
    if await idempotency_repo.exists(idempotency_key):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Operation already completed"
        )

    # Вставка ключа идемпотентности
    await idempotency_repo.create(idempotency_key, user_id=123, operation="create_product")

    product_repo = ProductRepository(db)

    # Проверяем, существует ли товар с таким именем
    existing_product = await product_repo.get_by_name(product_data.name)
    if existing_product:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Product with this name already exists"
        )

    # Создаем новый продукт
    product = Product(
        name=product_data.name,
        description=product_data.description,
        price=product_data.price,
        is_active=True
    )

    await product_repo.create(product)
    await db.commit()

    # Кэшируем продукт в Redis
    await redis.set(f"product_{product.id}", product_data.json(), ex=3600)  # Кэшируем на 1 час

    return ProductOut.model_validate(product, from_attributes=True)


@router.get("/", response_model=list[ProductOut])
async def get_products(
    db: AsyncSession = Depends(get_db_session),
):
    product_repo = ProductRepository(db)
    products = await product_repo.get_all_active()
    return [ProductOut.model_validate(product, from_attributes=True) for product in products]


@router.get("/{product_id}", response_model=ProductOut)
async def get_product(
    product_id: int,
    db: AsyncSession = Depends(get_db_session),
):
    product_repo = ProductRepository(db)
    product = await product_repo.get_active(product_id)
    if not product:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Product not found"
        )
    return ProductOut.model_validate(product, from_attributes=True)


@router.patch("/{product_id}/deactivate")
async def deactivate_product(
    product_id: int,
    db: AsyncSession = Depends(get_db_session),
):
    product_repo = ProductRepository(db)
    product = await product_repo.get_active(product_id)
    if not product:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Product not found"
        )
    
    product.is_active = False
    await db.commit()
    
    return {"message": "Product deactivated successfully"}


# Существующие эндпоинты остаются без изменений:
@router.post(
    "/{product_id}/purchase",
    response_model=list[InventoryItemOut],
    dependencies=[Depends(rate_limiter)],
)
async def purchase_product_endpoint(
    product_id: int,
    user_id: int = Query(..., description="ID пользователя, покупающего товар"),
    db: AsyncSession = Depends(get_db_session),
    redis: Redis = Depends(get_redis_client),
):
    data = await purchase_product(db, redis, user_id=user_id, product_id=product_id)
    return [InventoryItemOut(**item) for item in data]


@router.post(
    "/{product_id}/use",
    response_model=list[InventoryItemOut],
    dependencies=[Depends(rate_limiter)],
)
async def use_product_endpoint(
    product_id: int,
    user_id: int = Query(..., description="ID пользователя, использующего товар"),
    db: AsyncSession = Depends(get_db_session),
    redis: Redis = Depends(get_redis_client),
):
    data = await use_consumable(db, redis, user_id=user_id, product_id=product_id)
    return [InventoryItemOut(**item) for item in data]