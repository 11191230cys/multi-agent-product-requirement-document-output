"""
PostgreSQL 异步连接管理
使用 SQLAlchemy 2.0 async + asyncpg
"""
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.orm import DeclarativeBase

from app.config import settings

# 异步引擎
engine = create_async_engine(
    settings.postgres.async_url,
    echo=settings.app.env == "development",
    pool_size=10,
    max_overflow=20,
    pool_pre_ping=True,
)

# 异步会话工厂
AsyncSessionLocal = async_sessionmaker(
    engine,
    class_=AsyncSession,
    expire_on_commit=False,
)


class Base(DeclarativeBase):
    """SQLAlchemy 声明式基类"""
    pass


async def init_postgres() -> None:
    """初始化 PostgreSQL 连接（创建所有表）"""
    # 导入所有模型以确保注册到 Base.metadata
    # from app.models.sql import *  # noqa: F401
    # async with engine.begin() as conn:
    #     await conn.run_sync(Base.metadata.create_all)
    pass


async def close_postgres() -> None:
    """关闭 PostgreSQL 连接池"""
    await engine.dispose()


async def get_db() -> AsyncSession:
    """FastAPI 依赖注入：获取数据库会话"""
    async with AsyncSessionLocal() as session:
        try:
            yield session
        finally:
            await session.close()
