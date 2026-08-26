"""
PRD 相关 Pydantic Schema
"""
from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field


class PRDExportRequest(BaseModel):
    """PRD 导出请求"""
    format: str = Field("markdown", description="导出格式: markdown/word")
    include_agent_outputs: bool = Field(True, description="是否包含各Agent产出附录")


class PRDResponse(BaseModel):
    """PRD 文档响应"""
    id: str
    session_id: str
    title: str
    content: str
    version: str
    word_count: int
    status: str
    created_at: Optional[datetime] = None

    model_config = {"from_attributes": True}


class PRDListResponse(BaseModel):
    """PRD 列表响应"""
    items: list[PRDResponse]
    total: int
