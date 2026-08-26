"""
短期记忆服务（Redis）

存储内容：
  - 会话状态（LangGraph State）
  - 对话历史（消息列表）
  - LangGraph Checkpoint（图执行状态）
  - HITL 等待状态

所有数据设置 TTL，默认 24 小时。
"""
import json
from typing import Any, Optional

from app.db.redis import get_redis
from app.utils.logger import get_logger

logger = get_logger("short_term_memory")

# Key 前缀
KEY_PREFIX = "prd"

# 默认 TTL（24 小时）
DEFAULT_TTL = 86400


class ShortTermMemory:
    """短期记忆服务（基于 Redis）"""

    def __init__(self, ttl: int = DEFAULT_TTL):
        self.ttl = ttl
        self.redis = get_redis()

    def _key(self, session_id: str, suffix: str) -> str:
        return f"{KEY_PREFIX}:session:{session_id}:{suffix}"

    # ═══════════════════════════════════════════
    # 会话状态
    # ═══════════════════════════════════════════

    async def save_state(self, session_id: str, state: dict[str, Any]) -> None:
        """保存会话状态（完整 LangGraph State）"""
        key = self._key(session_id, "state")
        await self.redis.set(key, json.dumps(state, ensure_ascii=False), ex=self.ttl)
        logger.debug("state_saved", session_id=session_id)

    async def get_state(self, session_id: str) -> Optional[dict[str, Any]]:
        """获取会话状态"""
        key = self._key(session_id, "state")
        data = await self.redis.get(key)
        return json.loads(data) if data else None

    async def delete_state(self, session_id: str) -> None:
        """删除会话状态"""
        key = self._key(session_id, "state")
        await self.redis.delete(key)

    # ═══════════════════════════════════════════
    # 对话历史
    # ═══════════════════════════════════════════

    async def append_message(self, session_id: str, role: str, content: str, **extra) -> None:
        """追加一条对话消息"""
        from datetime import datetime, timezone

        key = self._key(session_id, "messages")
        message = {
            "role": role,
            "content": content,
            "timestamp": datetime.now(timezone.utc).isoformat(),
            **extra,
        }
        await self.redis.rpush(key, json.dumps(message, ensure_ascii=False))
        await self.redis.expire(key, self.ttl)

    async def get_messages(self, session_id: str, limit: int = 100) -> list[dict]:
        """获取对话历史（最近 N 条）"""
        key = self._key(session_id, "messages")
        messages = await self.redis.lrange(key, -limit, -1)
        return [json.loads(m) for m in messages]

    async def clear_messages(self, session_id: str) -> None:
        """清空对话历史"""
        key = self._key(session_id, "messages")
        await self.redis.delete(key)

    # ═══════════════════════════════════════════
    # HITL 状态
    # ═══════════════════════════════════════════

    async def set_hitl_pending(self, session_id: str, hitl_type: str, data: dict) -> None:
        """设置 HITL 等待状态"""
        key = self._key(session_id, "hitl")
        payload = {
            "pending": True,
            "hitl_type": hitl_type,
            "data": data,
        }
        await self.redis.set(key, json.dumps(payload, ensure_ascii=False), ex=self.ttl)

    async def get_hitl_status(self, session_id: str) -> Optional[dict]:
        """获取 HITL 状态"""
        key = self._key(session_id, "hitl")
        data = await self.redis.get(key)
        return json.loads(data) if data else None

    async def clear_hitl(self, session_id: str) -> None:
        """清除 HITL 状态"""
        key = self._key(session_id, "hitl")
        await self.redis.delete(key)

    # ═══════════════════════════════════════════
    # 会话管理
    # ═══════════════════════════════════════════

    async def session_exists(self, session_id: str) -> bool:
        """检查会话是否存在"""
        key = self._key(session_id, "state")
        return await self.redis.exists(key) > 0

    async def list_sessions(self, user_id: Optional[str] = None) -> list[str]:
        """列出所有会话 ID（可选按用户过滤）"""
        # 简单实现：扫描所有 state key
        pattern = f"{KEY_PREFIX}:session:*:state"
        keys = await self.redis.keys(pattern)
        session_ids = []
        for key in keys:
            # 从 key 中提取 session_id
            parts = key.split(":")
            if len(parts) >= 4:
                session_ids.append(parts[3])
        return session_ids


# 全局单例
_short_term_memory: Optional[ShortTermMemory] = None


def get_short_term_memory() -> ShortTermMemory:
    """获取短期记忆服务单例"""
    global _short_term_memory
    if _short_term_memory is None:
        _short_term_memory = ShortTermMemory()
    return _short_term_memory
