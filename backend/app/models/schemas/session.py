"""
会话相关 Pydantic Schema
"""
from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field


# ═══════════════════════════════════════════
# 请求 Schema
# ═══════════════════════════════════════════

class CreateSessionRequest(BaseModel):
    """创建会话请求"""
    user_id: str = Field(..., description="用户ID")
    project_id: Optional[str] = Field(None, description="关联项目ID")
    user_input: str = Field(..., min_length=1, description="用户初始输入")
    auto_mode: bool = Field(False, description="是否开启自动模式（跳过部分HITL）")


class SendMessageRequest(BaseModel):
    """发送消息请求"""
    user_id: str = Field(..., description="用户ID")
    content: str = Field(..., min_length=1, description="消息内容")


# ═══════════════════════════════════════════
# 响应 Schema
# ═══════════════════════════════════════════

class SessionResponse(BaseModel):
    """会话响应"""
    id: str
    user_id: str
    project_id: Optional[str] = None
    title: Optional[str] = None
    status: str
    current_stage: str
    auto_mode: bool
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

    model_config = {"from_attributes": True}


class SessionListResponse(BaseModel):
    """会话列表响应"""
    items: list[SessionResponse]
    total: int
    limit: int
    offset: int


class SessionStateResponse(BaseModel):
    """会话完整状态响应"""
    session_id: str
    current_stage: str
    hitl_pending: bool
    hitl_type: Optional[str] = None
    requirement: Optional[dict] = None
    competitive_analysis: Optional[dict] = None
    function_decomposition: Optional[dict] = None
    technical_evaluation: Optional[dict] = None
    prd_draft: Optional[str] = None
    prd_final: Optional[str] = None
    messages: list[dict] = []
