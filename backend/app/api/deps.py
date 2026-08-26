"""
API 依赖注入
"""
from typing import AsyncGenerator

from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.postgres import AsyncSessionLocal
from app.services.memory.short_term import ShortTermMemory, get_short_term_memory
from app.services.llm.client import DeepSeekClient, get_llm


async def get_db() -> AsyncGenerator[AsyncSession, None]:
    """获取数据库会话"""
    async with AsyncSessionLocal() as session:
        try:
            yield session
        finally:
            await session.close()


def get_memory() -> ShortTermMemory:
    """获取短期记忆服务"""
    return get_short_term_memory()


def get_llm_client() -> DeepSeekClient:
    """获取 LLM 客户端"""
    return get_llm()
