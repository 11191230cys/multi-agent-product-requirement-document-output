"""
会话 SQLAlchemy 模型
"""
from datetime import datetime

from sqlalchemy import String, Text, DateTime, func
from sqlalchemy.orm import Mapped, mapped_column

from app.db.postgres import Base


class Session(Base):
    """会话表"""

    __tablename__ = "sessions"

    id: Mapped[str] = mapped_column(String(64), primary_key=True, comment="会话ID")
    user_id: Mapped[str] = mapped_column(String(64), index=True, comment="用户ID")
    project_id: Mapped[str | None] = mapped_column(String(64), index=True, nullable=True, comment="项目ID")
    title: Mapped[str | None] = mapped_column(String(255), nullable=True, comment="会话标题")
    initial_input: Mapped[str] = mapped_column(Text, default="", comment="初始用户输入")
    status: Mapped[str] = mapped_column(String(32), default="in_progress", comment="状态: in_progress/completed/failed")
    current_stage: Mapped[str] = mapped_column(String(32), default="init", comment="当前阶段")
    auto_mode: Mapped[bool] = mapped_column(default=False, comment="自动模式")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
    completed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "user_id": self.user_id,
            "project_id": self.project_id,
            "title": self.title,
            "initial_input": self.initial_input,
            "status": self.status,
            "current_stage": self.current_stage,
            "auto_mode": self.auto_mode,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
            "completed_at": self.completed_at.isoformat() if self.completed_at else None,
        }
