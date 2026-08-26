"""
PRD 文档 SQLAlchemy 模型
"""
from datetime import datetime

from sqlalchemy import String, Text, Integer, DateTime, ForeignKey, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.postgres import Base


class PRDDocument(Base):
    """PRD 文档表（版本化）"""

    __tablename__ = "prd_documents"

    id: Mapped[str] = mapped_column(String(64), primary_key=True, comment="文档ID")
    session_id: Mapped[str] = mapped_column(String(64), ForeignKey("sessions.id"), index=True, comment="关联会话ID")
    user_id: Mapped[str] = mapped_column(String(64), index=True, comment="用户ID")
    project_id: Mapped[str | None] = mapped_column(String(64), index=True, nullable=True, comment="项目ID")
    title: Mapped[str] = mapped_column(String(255), comment="文档标题")
    content: Mapped[str] = mapped_column(Text, comment="文档内容（Markdown）")
    version: Mapped[str] = mapped_column(String(32), default="1.0", comment="版本号")
    word_count: Mapped[int] = mapped_column(Integer, default=0, comment="字数")
    status: Mapped[str] = mapped_column(String(32), default="draft", comment="状态: draft/final/archived")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "session_id": self.session_id,
            "user_id": self.user_id,
            "project_id": self.project_id,
            "title": self.title,
            "content": self.content,
            "version": self.version,
            "word_count": self.word_count,
            "status": self.status,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }
