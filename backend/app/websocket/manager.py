"""
WebSocket 连接管理器

管理所有 WebSocket 连接，支持：
  - 按 session_id 分组管理连接
  - 向指定会话推送消息
  - 广播消息
  - 连接生命周期管理
"""
from typing import Optional
from collections import defaultdict

from fastapi import WebSocket
from app.utils.logger import get_logger

logger = get_logger("websocket_manager")


class ConnectionManager:
    """WebSocket 连接管理器"""

    def __init__(self):
        # session_id -> list of WebSocket connections
        self._connections: dict[str, list[WebSocket]] = defaultdict(list)
        # 全局连接计数
        self._total_connections: int = 0

    async def connect(self, websocket: WebSocket, session_id: str) -> None:
        """接受 WebSocket 连接并注册"""
        await websocket.accept()
        self._connections[session_id].append(websocket)
        self._total_connections += 1
        logger.info(
            "websocket_connected",
            session_id=session_id,
            total=self._total_connections,
        )

    def disconnect(self, websocket: WebSocket, session_id: str) -> None:
        """断开 WebSocket 连接"""
        if session_id in self._connections:
            if websocket in self._connections[session_id]:
                self._connections[session_id].remove(websocket)
                self._total_connections -= 1
                if not self._connections[session_id]:
                    del self._connections[session_id]
        logger.info(
            "websocket_disconnected",
            session_id=session_id,
            total=self._total_connections,
        )

    async def send_to_session(self, session_id: str, message: dict) -> int:
        """
        向指定会话的所有连接推送消息

        Args:
            session_id: 会话 ID
            message: 消息内容（会被序列化为 JSON）

        Returns:
            成功推送的连接数
        """
        import json

        if session_id not in self._connections:
            return 0

        message_json = json.dumps(message, ensure_ascii=False)
        sent_count = 0
        dead_connections = []

        for connection in self._connections[session_id]:
            try:
                await connection.send_text(message_json)
                sent_count += 1
            except Exception as e:
                logger.warning("websocket_send_failed", error=str(e))
                dead_connections.append(connection)

        # 清理失效连接
        for dead in dead_connections:
            self.disconnect(dead, session_id)

        return sent_count

    async def broadcast(self, message: dict) -> int:
        """向所有连接广播消息"""
        sent_count = 0
        for session_id in list(self._connections.keys()):
            sent_count += await self.send_to_session(session_id, message)
        return sent_count

    def get_session_connections(self, session_id: str) -> int:
        """获取指定会话的连接数"""
        return len(self._connections.get(session_id, []))

    @property
    def total_connections(self) -> int:
        """获取总连接数"""
        return self._total_connections


# 全局单例
_manager: Optional[ConnectionManager] = None


def get_connection_manager() -> ConnectionManager:
    """获取 WebSocket 连接管理器单例"""
    global _manager
    if _manager is None:
        _manager = ConnectionManager()
    return _manager
