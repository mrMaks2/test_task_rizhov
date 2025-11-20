from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.product import Product


class ProductRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def get_active(self, product_id: int) -> Product | None:
        stmt = select(Product).where(Product.id == product_id, Product.is_active.is_(True))
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()

    async def get_by_ids(self, ids: list[int]) -> list[Product]:
        if not ids:
            return []
        stmt = select(Product).where(Product.id.in_(ids))
        result = await self.session.execute(stmt)
        return list(result.scalars().all())
    
    async def get_by_name(self, name: str) -> Product | None:
        stmt = select(Product).where(Product.name == name)
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()
    
    async def create(self, product: Product) -> Product:
        self.session.add(product)
        await self.session.flush()
        await self.session.refresh(product)
        return product

    async def get_all_active(self) -> list[Product]:
        stmt = select(Product).where(Product.is_active.is_(True))
        result = await self.session.execute(stmt)
        return list(result.scalars().all())
