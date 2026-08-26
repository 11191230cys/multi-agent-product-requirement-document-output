"""
WebSocket 路由

提供 WebSocket 端点，用于：
  - 客户端连接接收 Agent 执行状态推送
  - 心跳检测
  - 会话级别的消息推送
"""
from fastapi import APIRouter, WebSocket, WebSocketDisconnect, Query

from app.websocket.manager import get_connection_manager
from app.websocket.messages import create_message, WSMessageType
from app.utils.logger import get_logger

router = APIRouter()
logger = get_logger("ws_handler")


@router.websocket("/ws/{session_id}")
async def websocket_endpoint(
    websocket: WebSocket,
    session_id: str,
):
    """
    WebSocket 端点

    客户端连接后，会收到该会话的所有 Agent 执行状态推送。
    支持心跳：客户端发送 ping，服务端回复 pong。
    """
    manager = get_connection_manager()
    await manager.connect(websocket, session_id)

    try:
        # 发送连接成功消息
        await websocket.send_json(
            create_message(
                WSMessageType.PONG,
                session_id,
                {"message": "connected", "connections": manager.get_session_connections(session_id)},
            )
        )

        # 监听客户端消息（主要是心跳）
        while True:
            data = await websocket.receive_text()

            # 处理心跳
            if data.strip().lower() in ("ping", "{\"type\":\"ping\"}"):
                await websocket.send_json(
                    create_message(WSMessageType.PONG, session_id, {"message": "pong"})
                )
            else:
                logger.debug("websocket_message_received", session_id=session_id, data=data[:100])

    except WebSocketDisconnect:
        manager.disconnect(websocket, session_id)
        logger.info("websocket_client_disconnected", session_id=session_id)
    except Exception as e:
        logger.error("websocket_error", session_id=session_id, error=str(e))
        manager.disconnect(websocket, session_id)
