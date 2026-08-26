"""
WebSocket 消息类型定义

Agent 执行过程中通过 WebSocket 推送的消息类型：
  - stage_change: 阶段变化
  - agent_start: Agent 开始执行
  - agent_complete: Agent 执行完成
  - agent_output: Agent 产出数据
  - hitl_pending: 等待人工确认
  - hitl_resolved: 人工确认已处理
  - stream_token: LLM 流式 token
  - error: 错误信息
  - complete: 执行完成
"""
from typing import Any, Optional
from pydantic import BaseModel, Field


class WSMessage(BaseModel):
    """WebSocket 消息基类"""
    type: str = Field(..., description="消息类型")
    session_id: str = Field(..., description="会话 ID")
    timestamp: str = Field(..., description="时间戳 ISO8601")
    data: Optional[Any] = Field(None, description="消息数据")


def create_message(
    msg_type: str,
    session_id: str,
    data: Any = None,
) -> dict:
    """创建 WebSocket 消息字典"""
    from datetime import datetime, timezone

    return {
        "type": msg_type,
        "session_id": session_id,
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "data": data,
    }


# 消息类型常量
class WSMessageType:
    STAGE_CHANGE = "stage_change"
    AGENT_START = "agent_start"
    AGENT_COMPLETE = "agent_complete"
    AGENT_OUTPUT = "agent_output"
    HITL_PENDING = "hitl_pending"
    HITL_RESOLVED = "hitl_resolved"
    STREAM_TOKEN = "stream_token"
    STREAM_COMPLETE = "stream_complete"
    ERROR = "error"
    COMPLETE = "complete"
    PING = "ping"
    PONG = "pong"
