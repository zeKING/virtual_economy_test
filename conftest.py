import copy
from contextlib import asynccontextmanager
from typing import List, Callable

import pytest
import pytest_asyncio
from fastapi_cache import FastAPICache
from fastapi_cache.backends.inmemory import InMemoryBackend
from httpx import AsyncClient, ASGITransport
from sqlalchemy import event
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker, AsyncEngine
from starlette.testclient import TestClient

from app.dependencies import get_session
from app.main import app
from app.repository.base import Base
from app.shop.models import ProductType
from app.users.models import Role
from app.users.repositories import UserRepository
from app.users.services.auth_service import AuthService


@pytest.fixture(autouse=True)
def init_cache():
    FastAPICache.init(InMemoryBackend(), prefix="fastapi-virtual-cache-test")
    yield


@pytest_asyncio.fixture
async def session() -> AsyncSession:

    test_engine = create_async_engine('sqlite+aiosqlite:///:memory:')
    async with test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    await test_engine.dispose()

    test_engine = create_async_engine('sqlite+aiosqlite:///:memory:')
    async with test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    async with AsyncSession(test_engine, expire_on_commit=False) as session:
        yield session

    await test_engine.dispose()


@pytest_asyncio.fixture
async def client(session: AsyncSession) -> TestClient:

    def get_session_test():
        return session

    app.dependency_overrides[get_session] = get_session_test

    client = TestClient(app)
    yield client
    await FastAPICache.clear()
    app.dependency_overrides.clear()


@pytest_asyncio.fixture
async def generate_headers():
    async def generate(role: Role, session: AsyncSession):
        user_repo = UserRepository(session)
        user = await user_repo.create(username=str(role),
                                      email=f'{str(role)}@gmail.com',
                                      password=str(role),
                                      role=role)

        token = AuthService.create_access_token(user.id)
        return {'Authorization': token}

    return generate


@pytest.fixture
def products_data() -> List[dict]:
    return [{
        "name": "Буст на день",
        "description": "Описание",
        "type": ProductType.CONSUMABLE,
        "price": 100
    },
    {
        "name": "Премиум-статус",
        "description": "Описание",
        "type": ProductType.PERMANENT,
        "price": 500
    }]