import os
from functools import lru_cache
from typing import Literal
from dotenv import load_dotenv
from pydantic import BaseModel
from urllib.parse import quote_plus

load_dotenv()


class Settings(BaseModel):
    app_name: str
    env: Literal["dev", "prod", "test"]

    database_url: str
    redis_url: str

    inventory_ttl_seconds: int
    popular_products_ttl_seconds: int
    add_funds_max: int

    celery_broker_url: str
    celery_result_backend: str

    model_config = {"extra": "ignore"}


@lru_cache
def get_settings() -> Settings:
    DB_HOST=os.getenv("DB_HOST", "db")
    DB_PORT=os.getenv("DB_PORT", "5432")
    DB_NAME=os.getenv("DB_NAME", "app_db")
    DB_USER = quote_plus(os.getenv("DB_USER", "exemp_user"))
    DB_PASSWORD = quote_plus(os.getenv("DB_PASSWORD", "exemp_pass"))
    DB_DRIVER = os.getenv("DB_DRIVER", "postgresql+asyncpg")
    DATABASE_URL = f'{DB_DRIVER}://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}'
    return Settings(
        app_name=os.getenv("APP_NAME", "Virtual Economy Service"),
        env=os.getenv("ENV", "dev"),
        database_url=DATABASE_URL,
        redis_url=os.getenv("REDIS_URL", "redis://localhost:6379/0"),
        inventory_ttl_seconds=int(os.getenv("INVENTORY_TTL_SECONDS", "300")),
        popular_products_ttl_seconds=int(os.getenv("POPULAR_PRODUCTS_TTL_SECONDS", "3600")),
        add_funds_max=int(os.getenv("ADD_FUNDS_MAX", "1000000")),
        celery_broker_url=os.getenv("CELERY_BROKER_URL", "redis://localhost:6379/1"),
        celery_result_backend=os.getenv("CELERY_RESULT_BACKEND", "redis://localhost:6379/2"),
    )
