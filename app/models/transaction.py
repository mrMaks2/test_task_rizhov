from enum import Enum as PyEnum
from sqlalchemy import (
    Integer,
    ForeignKey,
    DateTime,
    func,
    Enum,
    Index,
)
from sqlalchemy.orm import Mapped, mapped_column
from app.models.base import Base


class TransactionStatus(str, PyEnum):
    pending = "pending"
    completed = "completed"
    failed = "failed"


class Transaction(Base):
    __tablename__ = "transactions"
    __table_args__ = (
        Index("ix_tx_user_id", "user_id"),
        Index("ix_tx_product_id_created_at", "product_id", "created_at"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"))
    product_id: Mapped[int | None] = mapped_column(ForeignKey("products.id"), nullable=True)
    amount: Mapped[int] = mapped_column(Integer)
    status: Mapped[TransactionStatus] = mapped_column(Enum(TransactionStatus, name="tx_status"))
    created_at: Mapped[DateTime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
