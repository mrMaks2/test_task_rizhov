from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.inventory import Inventory


class InventoryRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def get_by_user_product(self, user_id: int, product_id: int) -> Inventory | None:
        stmt = select(Inventory).where(
            Inventory.user_id == user_id,
            Inventory.product_id == product_id,
        )
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()

    async def upsert_quantity(self, user_id: int, product_id: int, delta: int) -> Inventory:
        inv = await self.get_by_user_product(user_id, product_id)
        if inv is None:
            inv = Inventory(user_id=user_id, product_id=product_id, quantity=max(delta, 0))
            self.session.add(inv)
        else:
            inv.quantity += delta
            if inv.quantity < 0:
                inv.quantity = 0
        await self.session.flush()
        return inv

    async def get_user_inventory_join_product(self, user_id: int):
        from app.models.product import Product

        stmt = (
            select(Inventory, Product)
            .join(Product, Inventory.product_id == Product.id)
            .where(Inventory.user_id == user_id)
        )
        result = await self.session.execute(stmt)
        return result.all()
