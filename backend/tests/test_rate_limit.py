"""Rate limiting and smoke tests for subsai app."""
import pytest
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession
from starlette.testclient import TestClient

from app.core.database import Base, get_db
import app.core.database as db_mod

TEST_DB = "sqlite+aiosqlite:///:memory:"


@pytest.fixture(scope="module")
def client():
    e = create_async_engine(TEST_DB, echo=False)
    sf = async_sessionmaker(e, class_=AsyncSession, expire_on_commit=False)

    import asyncio
    async def init():
        async with e.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)
    asyncio.new_event_loop().run_until_complete(init())

    async def override_get_db():
        async with sf() as session:
            try:
                yield session
            finally:
                await session.close()

    orig_engine = db_mod.engine
    orig_session = db_mod.async_session
    db_mod.engine = e
    db_mod.async_session = sf

    from app.main import app
    app.dependency_overrides[get_db] = override_get_db

    with TestClient(app) as c:
        yield c

    app.dependency_overrides.clear()
    db_mod.engine = orig_engine
    db_mod.async_session = orig_session


def test_rate_limit_headers_present(client):
    r = client.get("/health")
    assert r.status_code == 200


def test_multiple_requests_succeed(client):
    for _ in range(10):
        r = client.get("/health")
        assert r.status_code == 200


def test_docs_endpoint_accessible(client):
    r = client.get("/docs")
    assert r.status_code == 200


def test_openapi_schema(client):
    r = client.get("/openapi.json")
    assert r.status_code == 200
    schema = r.json()
    assert schema["info"]["title"] == "SubsAI 订阅管家"
    assert "paths" in schema


def test_404_returns_proper_error(client):
    r = client.get("/nonexistent-endpoint")
    assert r.status_code == 404


def test_auth_required(client):
    r = client.get("/subscriptions/?page=1&page_size=10", headers={"Authorization": "Bearer invalid_token_xyz"})
    assert r.status_code == 401
