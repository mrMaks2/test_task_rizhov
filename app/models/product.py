from enum import Enum as PyEnum
from sqlalchemy import (
    Integer,
    String,
    Boolean,
    Enum,
    Text
)
from sqlalchemy.orm import Mapped, mapped_column
from app.models.base import Base
from sqlalchemy import Index


class ProductType(str, PyEnum):
    consumable = "consumable"
    permanent = "permanent"


class Product(Base):
    __tablename__ = "products"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(100), unique=True, index=True)
    description: Mapped[str | None] = mapped_column(Text())
    price: Mapped[int] = mapped_column(Integer)
    type: Mapped[ProductType] = mapped_column(Enum(ProductType, name="product_type"))
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)

    __table_args__ = (
        Index('ix_product_name', 'name'),
    )
