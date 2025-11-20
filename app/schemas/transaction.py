from typing import Literal
from pydantic import BaseModel

TransactionStatusLiteral = Literal["pending", "completed", "failed"]


class TransactionOut(BaseModel):
    id: int
    user_id: int
    product_id: int | None
    amount: int
    status: TransactionStatusLiteral