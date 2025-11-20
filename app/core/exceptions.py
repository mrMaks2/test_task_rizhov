from fastapi import HTTPException, status


class BusinessError(HTTPException):
    pass


class NotEnoughBalanceError(BusinessError):
    def __init__(self):
        super().__init__(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Недостаточно средств на балансе",
        )


class ProductInactiveError(BusinessError):
    def __init__(self):
        super().__init__(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Товар недоступен для покупки",
        )


class ProductAlreadyOwnedError(BusinessError):
    def __init__(self):
        super().__init__(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Постоянный товар уже куплен",
        )


class InventoryItemNotFoundError(BusinessError):
    def __init__(self):
        super().__init__(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Товар отсутствует в инвентаре или не является расходуемым",
        )


class IdempotencyKeyRequired(BusinessError):
    def __init__(self):
        super().__init__(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Заголовок Idempotency-Key обязателен",
        )

class UserExistsError(BufferError):
    def __init__(self):
        super().__init__(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Пользователь с таким никои или почтой существует",
        )

class ProductExistsError(BufferError):
    def __init__(self):
        super().__init__(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Товар с таким именем существует",
        )