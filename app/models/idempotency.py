from sqlalchemy import (
    Integer,
    String,
    DateTime,
    func,
    UniqueConstraint
)
from sqlalchemy.orm import Mapped, mapped_column
from app.models.base import Base


class IdempotencyKey(Base):
    __tablename__ = "idempotency_keys"
    __table_args__ = (UniqueConstraint("key", name="uq_idempotency_key"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    key: Mapped[str] = mapped_column(String(128))
    user_id: Mapped[int]
    operation: Mapped[str] = mapped_column(String(50))
    created_at: Mapped[DateTime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
