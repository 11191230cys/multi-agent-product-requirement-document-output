"""
Agent 产出快照 SQLAlchemy 模型
"""
from datetime import datetime

from sqlalchemy import String, Text, Integer, JSON, DateTime, ForeignKey, func
from sqlalchemy.orm import Mapped, mapped_column

from app.db.postgres import Base


class AgentOutput(Base):
    """Agent 产出快照表"""

    __tablename__ = "agent_outputs"

    id: Mapped[str] = mapped_column(String(64), primary_key=True, comment="产出ID")
    session_id: Mapped[str] = mapped_column(String(64), ForeignKey("sessions.id"), index=True, comment="关联会话ID")
    agent_name: Mapped[str] = mapped_column(String(64), index=True, comment="Agent名称")
    iteration: Mapped[int] = mapped_column(Integer, default=1, comment="迭代次数（HITL回环后递增）")
    output_data: Mapped[dict] = mapped_column(JSON, comment="产出数据（JSON）")
    input_summary: Mapped[str | None] = mapped_column(Text, nullable=True, comment="输入摘要")
    tokens_used: Mapped[int] = mapped_column(Integer, default=0, comment="消耗token数")
    duration_ms: Mapped[int] = mapped_column(Integer, default=0, comment="执行耗时（毫秒）")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "session_id": self.session_id,
            "agent_name": self.agent_name,
            "iteration": self.iteration,
            "output_data": self.output_data,
            "input_summary": self.input_summary,
            "tokens_used": self.tokens_used,
            "duration_ms": self.duration_ms,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }
