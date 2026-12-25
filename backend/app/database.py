from sqlalchemy.ext.asyncio import (
    create_async_engine,
    async_sessionmaker,
    AsyncSession
)

from sqlalchemy import URL
from sqlalchemy.orm import DeclarativeBase

from app.config import settings


# 1. Create database URL
DATABASE_URL = URL.create(
    drivername="mysql+asyncmy",
    username=settings.DB_USER,
    password=settings.DB_PASSWORD,
    host=settings.DB_HOST,
    port=settings.DB_PORT,
    database=settings.DB_NAME
)


# 2. Create async engine
engine = create_async_engine(
    DATABASE_URL,
    echo=True,
    pool_pre_ping=True,
    connect_args={
        "allow_public_key_retrieval": True
    }
)


# 3. Create async session factory
AsyncSessionLocal = async_sessionmaker(
    bind=engine,
    class_=AsyncSession,
    expire_on_commit=False
)


# 4. Base class for database models
class Base(DeclarativeBase):
    pass


# 5. Database dependency
async def get_db():

    async with AsyncSessionLocal() as session:
        yield session