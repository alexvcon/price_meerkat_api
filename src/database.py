import ssl
from typing import AsyncGenerator

from sqlalchemy.ext.asyncio import AsyncEngine, AsyncSession, create_async_engine, async_sessionmaker
from sqlalchemy.orm import DeclarativeBase
from sqlalchemy.pool import NullPool

from src.config import settings


def normalize_database_url(url: str) -> str:
    if url.startswith("postgresql://"):
        return "postgresql+asyncpg://" + url[len("postgresql://") :]
    return url


def build_connect_args() -> dict:
    connect_args: dict = {"statement_cache_size": 0}
    if settings.database_ssl_verify:
        ssl_context = ssl.create_default_context()
        connect_args["ssl"] = ssl_context
    return connect_args


class Base(DeclarativeBase):
    pass


connect_args = build_connect_args()

engine = create_async_engine(
    normalize_database_url(settings.database_url),
    echo=settings.db_echo,
    connect_args=connect_args,
)

#todo da rivedere
def create_migration_engine() -> AsyncEngine:
    return create_async_engine(
        normalize_database_url(settings.database_url),
        poolclass=NullPool,
        connect_args=connect_args,
    )

async_session_maker = async_sessionmaker(
    bind=engine,
    expire_on_commit=False
)


async def get_async_session() -> AsyncGenerator[AsyncSession, None]:
    async with async_session_maker() as session:
        yield session
