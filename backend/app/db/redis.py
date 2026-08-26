"""
Redis 连接管理
用于短期记忆：会话状态、对话历史、LangGraph checkpoint
"""
from typing import Optional

import redis.asyncio as aioredis

from app.config import settings

# 异步 Redis 客户端
redis_client: Optional[aioredis.Redis] = None


async def init_redis() -> None:
    """初始化 Redis 连接"""
    global redis_client
    redis_client = aioredis.from_url(
        settings.redis.url,
        encoding="utf-8",
        decode_responses=True,
        max_connections=20,
    )
    # 测试连接
    await redis_client.ping()


async def close_redis() -> None:
    """关闭 Redis 连接"""
    global redis_client
    if redis_client:
        await redis_client.close()
        redis_client = None


def get_redis() -> aioredis.Redis:
    """获取 Redis 客户端"""
    if redis_client is None:
        raise RuntimeError("Redis 未初始化，请先调用 init_redis()")
    return redis_client


# ── 短期记忆操作封装 ──

async def set_session_state(session_id: str, state: dict, ttl: int = 86400) -> None:
    """存储会话状态到 Redis"""
    import json
    r = get_redis()
    key = f"prd:session:{session_id}:state"
    await r.set(key, json.dumps(state, ensure_ascii=False), ex=ttl)


async def get_session_state(session_id: str) -> Optional[dict]:
    """从 Redis 获取会话状态"""
    import json
    r = get_redis()
    key = f"prd:session:{session_id}:state"
    data = await r.get(key)
    return json.loads(data) if data else None


async def append_message(session_id: str, message: dict, ttl: int = 86400) -> None:
    """追加对话消息到 Redis List"""
    import json
    r = get_redis()
    key = f"prd:session:{session_id}:messages"
    await r.rpush(key, json.dumps(message, ensure_ascii=False))
    await r.expire(key, ttl)


async def get_messages(session_id: str, limit: int = 100) -> list[dict]:
    """获取对话历史"""
    import json
    r = get_redis()
    key = f"prd:session:{session_id}:messages"
    messages = await r.lrange(key, -limit, -1)
    return [json.loads(m) for m in messages]
