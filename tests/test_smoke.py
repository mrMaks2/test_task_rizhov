import httpx
import pytest
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from app.api import deps
from app.core.config import get_settings
from app.main import app as fastapi_app
from app.models.base import Base


@pytest.fixture(scope="session")
async def test_engine():
    """
    Тестовый async-движок для БД.
    Использует тот же DATABASE_URL, что и приложение,
    но самостоятельно создаёт схемы через Base.metadata.create_all.
    """
    settings = get_settings()
    engine = create_async_engine(
        settings.database_url,
        echo=False,
        future=True,
    )
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield engine
    await engine.dispose()


@pytest.fixture(scope="session")
def async_session_factory(test_engine):
    """
    Фабрика сессий для тестов (async_sessionmaker).
    """
    return async_sessionmaker(
        test_engine,
        expire_on_commit=False,
        class_=AsyncSession,
    )


@pytest.fixture(autouse=True)
async def override_dependencies(async_session_factory):
    """
    Автоматически переопределяем зависимости FastAPI:
    - get_db_session → используем наш тестовый движок и сессии
    - get_redis_client → подсовываем фейковый Redis, чтобы тесты не требовали реальный Redis
    """

    async def override_get_db_session():
        async with async_session_factory() as session:
            yield session

    class FakeRedis:
        async def ping(self):
            return True

        async def incr(self, key: str):
            # для rate limiting
            return 1

        async def expire(self, key: str, seconds: int):
            return True

    async def override_get_redis_client():
        return FakeRedis()

    # Переопределяем зависимости в приложении
    fastapi_app.dependency_overrides[deps.get_db_session] = override_get_db_session
    fastapi_app.dependency_overrides[deps.get_redis_client] = override_get_redis_client

    yield

    # Чистим overrides после каждого теста
    fastapi_app.dependency_overrides.clear()


@pytest.fixture
def client():
    """
    HTTP-клиент для асинхронного тестирования FastAPI-приложения.
    """
    return httpx.AsyncClient(transport=httpx.ASGITransport(app=fastapi_app), base_url="http://test")


@pytest.mark.asyncio
async def test_health(client):
    # Используем await для асинхронного вызова
    resp = await client.get("/health")
    assert resp.status_code == 200
    body = resp.json()
    assert body["status"] == "ok"
    # фейковый Redis возвращает True
    assert body["redis"] is True