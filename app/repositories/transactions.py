from datetime import datetime, timedelta, timezone
from sqlalchemy import select, func, desc, String
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.transaction import Transaction, TransactionStatus

class TransactionRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def create(
        self,
        user_id: int,
        product_id: int | None,
        amount: int,
        status: TransactionStatus,
    ) -> Transaction:
        tx = Transaction(
            user_id=user_id,
            product_id=product_id,
            amount=amount,
            status=status,
        )
        self.session.add(tx)
        await self.session.flush()
        return tx

    async def update_status(self, tx: Transaction, status: TransactionStatus) -> None:
        tx.status = status
        await self.session.flush()

    async def get_popular_products_last_7_days(self, limit: int = 5):
        now = datetime.now(timezone.utc)
        since = now - timedelta(days=7)
        stmt = (
            select(
                Transaction.product_id,
                func.count(Transaction.id).label("cnt"),
            )
            .where(
                Transaction.created_at >= since,
                Transaction.status == TransactionStatus.completed,
                Transaction.product_id.isnot(None),
            )
            .group_by(Transaction.product_id)
            .order_by(desc("cnt"))
            .limit(limit)
        )
        result = await self.session.execute(stmt)
        return result.all()