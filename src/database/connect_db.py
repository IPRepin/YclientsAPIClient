import logging
from collections.abc import AsyncGenerator

from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker
from sqlalchemy.orm import DeclarativeBase
from src.config.config import settings as cfg

logger = logging.getLogger(__name__)

engine = create_async_engine(
    cfg.DATABASE_URL,
    future=True,
    echo=False,
    connect_args={"check_same_thread": False},
)

AsyncSessionFactory = async_sessionmaker(
    engine,
    autoflush=False,
    expire_on_commit=False,
)


class BaseModel(DeclarativeBase):
    pass


async def get_session() -> AsyncGenerator:
    async with AsyncSessionFactory() as session:
        yield session


async def init_db():
    async with engine.begin() as conn:
        await conn.run_sync(BaseModel.metadata.create_all)
