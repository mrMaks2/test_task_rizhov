from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.exc import IntegrityError

from app.core.exceptions import IdempotencyKeyRequired
from app.models.transaction import TransactionStatus
from app.repositories.idempotency import IdempotencyRepository
from app.repositories.transactions import TransactionRepository
from app.repositories.users import UserRepository


async def add_funds(
    session: AsyncSession,
    user_id: int,
    amount: int,
    idempotency_key: str | None,
):
    if not idempotency_key:
        raise IdempotencyKeyRequired()

    users_repo = UserRepository(session)
    tx_repo = TransactionRepository(session)
    idem_repo = IdempotencyRepository(session)

    async with session.begin():
        if await idem_repo.exists(idempotency_key):
            user = await users_repo.get(user_id)
            if not user:
                raise ValueError("User not found")
            return user

        user = await users_repo.get_for_update(user_id)
        if not user:
            raise ValueError("User not found")

        user.balance += amount
        await users_repo.save(user)

        await tx_repo.create(
            user_id=user.id,
            product_id=None,
            amount=amount,
            status=TransactionStatus.completed,
        )

        try:
            await idem_repo.create(idempotency_key, user.id, "add_funds")
        except IntegrityError:
            # другая транзакция уже создала этот ключ
            pass

    return user
