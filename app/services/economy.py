from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import (
    InventoryItemNotFoundError,
    NotEnoughBalanceError,
    ProductAlreadyOwnedError,
    ProductInactiveError,
)
from app.models.product import ProductType
from app.models.transaction import TransactionStatus
from app.repositories.inventory import InventoryRepository
from app.repositories.products import ProductRepository
from app.repositories.transactions import TransactionRepository
from app.repositories.users import UserRepository
from app.services.cache import cache_inventory, get_cached_inventory


async def build_inventory_for_user(session: AsyncSession, user_id: int) -> list[dict]:
    inventory_repo = InventoryRepository(session)
    rows = await inventory_repo.get_user_inventory_join_product(user_id)
    result: list[dict] = []
    for inv, product in rows:
        result.append(
            {
                "product_id": product.id,
                "name": product.name,
                "description": product.description,
                "type": product.type.value,
                "quantity": inv.quantity,
            }
        )
    return result


async def purchase_product(
    session: AsyncSession,
    redis,
    user_id: int,
    product_id: int,
):
    users_repo = UserRepository(session)
    products_repo = ProductRepository(session)
    inventory_repo = InventoryRepository(session)
    tx_repo = TransactionRepository(session)

    async with session.begin():
        user = await users_repo.get_for_update(user_id)
        if not user:
            raise ValueError("User not found")

        product = await products_repo.get_active(product_id)
        if not product:
            raise ProductInactiveError()

        if user.balance < product.price:
            raise NotEnoughBalanceError()

        if product.type == ProductType.permanent:
            inv = await inventory_repo.get_by_user_product(user_id, product_id)
            if inv and inv.quantity > 0:
                raise ProductAlreadyOwnedError()

        tx = await tx_repo.create(
            user_id=user.id,
            product_id=product.id,
            amount=product.price,
            status=TransactionStatus.pending,
        )

        user.balance -= product.price
        await users_repo.save(user)

        await inventory_repo.upsert_quantity(user.id, product.id, delta=1)

        await tx_repo.update_status(tx, TransactionStatus.completed)

    inv_data = await build_inventory_for_user(session, user_id)
    await cache_inventory(redis, user_id, inv_data)

    return inv_data


async def get_inventory(
    session: AsyncSession,
    redis,
    user_id: int,
) -> list[dict]:
    cached = await get_cached_inventory(redis, user_id)
    if cached is not None:
        return cached

    data = await build_inventory_for_user(session, user_id)
    await cache_inventory(redis, user_id, data)
    return data


async def use_consumable(
    session: AsyncSession,
    redis,
    user_id: int,
    product_id: int,
):
    users_repo = UserRepository(session)
    inventory_repo = InventoryRepository(session)
    products_repo = ProductRepository(session)

    async with session.begin():
        user = await users_repo.get_for_update(user_id)
        if not user:
            raise ValueError("User not found")

        product = await products_repo.get_active(product_id)
        if not product or product.type != ProductType.consumable:
            raise InventoryItemNotFoundError()

        inv = await inventory_repo.get_by_user_product(user_id, product_id)
        if not inv or inv.quantity <= 0:
            raise InventoryItemNotFoundError()

        inv.quantity -= 1
        await session.flush()

    data = await build_inventory_for_user(session, user_id)
    await cache_inventory(redis, user_id, data)
    return data
