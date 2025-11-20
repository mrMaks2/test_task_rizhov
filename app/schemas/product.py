from typing import Literal
from pydantic import BaseModel, ConfigDict, field_validator

ProductTypeLiteral = Literal["consumable", "permanent"]


class ProductCreate(BaseModel):
    name: str
    description: str | None = None
    price: int
    type: ProductTypeLiteral

    @field_validator("price")
    @classmethod
    def price_positive(cls, v: int) -> int:
        if v <= 0:
            raise ValueError("Цена должна быть положительной")
        return v

    @field_validator("type")
    @classmethod
    def type_valid(cls, v: str) -> str:
        if v not in ("consumable", "permanent"):
            raise ValueError("Неверный тип товара")
        return v


class ProductOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    description: str | None
    price: int
    type: ProductTypeLiteral
    is_active: bool

    @field_validator("type", mode="before")
    @classmethod
    def convert_enum_to_string(cls, v):
        if hasattr(v, 'value'):
            return v.value  # Преобразуем Enum в строку
        return v