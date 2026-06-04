import pytest
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession

from app.core.database import Base, get_db
import app.core.database as db_mod

TEST_DATABASE_URL = "sqlite+aiosqlite:///:memory:"


@pytest.fixture(scope="session")
def test_engine():
    e = create_async_engine(TEST_DATABASE_URL, echo=False)

    import asyncio
    async def init():
        async with e.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)

    loop = asyncio.new_event_loop()
    loop.run_until_complete(init())
    loop.close()
    return e


@pytest.fixture
def client(test_engine):
    session_factory = async_sessionmaker(test_engine, class_=AsyncSession, expire_on_commit=False)

    async def override_get_db():
        async with session_factory() as session:
            try:
                yield session
            finally:
                await session.close()

    # Monkey-patch the database module so lifespan uses SQLite too
    orig_engine = db_mod.engine
    orig_session = db_mod.async_session
    db_mod.engine = test_engine
    db_mod.async_session = session_factory

    from app.main import app
    from app.core.limiter import limiter
    app.dependency_overrides[get_db] = override_get_db

    # Disable rate limiting in tests
    limiter.enabled = False

    from starlette.testclient import TestClient
    with TestClient(app) as c:
        yield c

    limiter.enabled = True
    app.dependency_overrides.clear()
    db_mod.engine = orig_engine
    db_mod.async_session = orig_session
