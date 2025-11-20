from fastapi import APIRouter, Depends, Header
from redis.asyncio import Redis
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_db_session, get_redis_client, rate_limiter
from app.core.exceptions import UserExistsError
from app.models.user import User
from app.repositories.users import UserRepository
from app.schemas.inventory import InventoryItemOut
from app.schemas.user import AddFundsRequest, UserOut
from app.services.economy import get_inventory
from app.services.wallet import add_funds

router = APIRouter(prefix="/users", tags=["users"])


@router.post(
    "/{user_id}/add-funds",
    response_model=UserOut,
    dependencies=[Depends(rate_limiter)],
)
async def add_funds_endpoint(
    user_id: int,
    payload: AddFundsRequest,
    db: AsyncSession = Depends(get_db_session),
    idempotency_key: str | None = Header(default=None, alias="Idempotency-Key"),
):
    user = await add_funds(
        session=db,
        user_id=user_id,
        amount=payload.amount,
        idempotency_key=idempotency_key,
    )
    return UserOut.model_validate(user)


@router.get("/{user_id}/inventory", response_model=list[InventoryItemOut])
async def get_inventory_endpoint(
    user_id: int,
    db: AsyncSession = Depends(get_db_session),
    redis: Redis = Depends(get_redis_client),
):
    data = await get_inventory(db, redis, user_id)
    return [InventoryItemOut(**item) for item in data]

@router.post("/", response_model=UserOut)
async def create_user(
    username: str,
    email: str,
    db: AsyncSession = Depends(get_db_session),
):
    user_repo = UserRepository(db)
    
    # Проверяем, существует ли пользователь
    existing_user = await user_repo.get_by_username_or_email(username, email)
    if existing_user:
        raise UserExistsError()
    
    user = User(
        username=username,
        email=email,
        balance=0
    )
    
    await user_repo.save(user)
    await db.commit()
    
    return UserOut.model_validate(user, from_attributes=True)