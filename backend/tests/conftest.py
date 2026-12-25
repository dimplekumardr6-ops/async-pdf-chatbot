
import pytest
import pytest_asyncio

from sqlalchemy.ext.asyncio import (
    create_async_engine,
    async_sessionmaker,
    AsyncSession
)

from httpx import AsyncClient, ASGITransport

from app.database import Base, get_db
from app.main import app

# Import models so SQLAlchemy registers their tables
from app.models.user import User
from app.models.document import Document
from app.models.refresh_token import RefreshToken


# 1. Test database URL
TEST_DATABASE_URL = "sqlite+aiosqlite:///:memory:"


# 2. Create test engine
@pytest_asyncio.fixture
async def db_engine():

    engine = create_async_engine(
        TEST_DATABASE_URL,
        echo=False
    )

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    yield engine

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)

    await engine.dispose()


# 3. Create test database session
@pytest_asyncio.fixture
async def db_session(db_engine):

    TestSessionLocal = async_sessionmaker(
        bind=db_engine,
        class_=AsyncSession,
        expire_on_commit=False
    )

    async with TestSessionLocal() as session:
        yield session


# 4. Create HTTP test client
@pytest_asyncio.fixture
async def client(db_session, monkeypatch):

    async def override_get_db():
        yield db_session

    # Replace production database dependency
    app.dependency_overrides[get_db] = override_get_db

    # Prevent actual welcome emails
    async def mock_welcome_email(**kwargs):
        pass

    monkeypatch.setattr(
        "app.routers.auth.send_welcome_email",
        mock_welcome_email
    )

    transport = ASGITransport(app=app)

    async with AsyncClient(
        transport=transport,
        base_url="http://test"
    ) as test_client:
        yield test_client

    # Clean up dependency override
    app.dependency_overrides.clear()

@pytest_asyncio.fixture
async def authenticated_client(client, db_session):

    from app.dependencies import get_current_user

    user = User(
        username="Dimple",
        email="dimple_test@example.com",
        hashed_password="hashed_password",
        is_active=True
    )

    db_session.add(user)
    await db_session.commit()
    await db_session.refresh(user)

    async def override_current_user():
        return user

    app.dependency_overrides[get_current_user] = override_current_user

    yield client, user

    app.dependency_overrides.pop(get_current_user, None)