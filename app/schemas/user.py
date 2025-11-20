from pydantic import BaseModel, ConfigDict, EmailStr, field_validator
from app.core.config import get_settings

settings = get_settings()


class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    username: str
    email: EmailStr
    balance: int


class AddFundsRequest(BaseModel):
    amount: int

    @field_validator("amount")
    @classmethod
    def validate_amount(cls, v: int) -> int:
        if v <= 0:
            raise ValueError("Сумма должна быть больше 0")
        if v > settings.add_funds_max:
            raise ValueError(f"Сумма не может превышать {settings.add_funds_max}")
        return v