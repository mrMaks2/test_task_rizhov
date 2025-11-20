from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.idempotency import IdempotencyKey

class IdempotencyRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def exists(self, key: str) -> bool:
        stmt = select(IdempotencyKey).where(IdempotencyKey.key == key)
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none() is not None

    async def create(self, key: str, user_id: int, operation: str) -> IdempotencyKey:
        idem = IdempotencyKey(key=key, user_id=user_id, operation=operation)
        self.session.add(idem)
        await self.session.commit()
        return idem
