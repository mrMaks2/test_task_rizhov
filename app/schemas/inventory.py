from typing import Literal
from pydantic import BaseModel

ProductTypeLiteral = Literal["consumable", "permanent"]


class InventoryItemOut(BaseModel):
    product_id: int
    name: str
    description: str | None
    type: ProductTypeLiteral
    quantity: int