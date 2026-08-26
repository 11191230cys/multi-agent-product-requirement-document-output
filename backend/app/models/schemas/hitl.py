"""
HITL 相关 Pydantic Schema
"""
from typing import Optional, Any, Literal

from pydantic import BaseModel, Field


class HITLResolveRequest(BaseModel):
    """HITL 决策请求"""
    action: Literal["approve", "revise"] = Field(..., description="操作类型: approve=确认通过, revise=要求修改")
    feedback: Optional[str] = Field(None, description="修改意见（revise 时必填）")

    model_config = {
        "json_schema_extra": {
            "examples": [
                {"action": "approve"},
                {"action": "revise", "feedback": "需求中缺少对移动端的支持，请补充"},
            ]
        }
    }


class HITLStatusResponse(BaseModel):
    """HITL 状态响应"""
    session_id: str
    pending: bool
    hitl_type: Optional[str] = None
    display_name: Optional[str] = None
    message: Optional[str] = None
    data: Optional[Any] = None
