"""
SQLAlchemy 模型导出
确保所有模型在导入时注册到 Base.metadata
"""
from app.db.postgres import Base
from app.models.sql.session import Session
from app.models.sql.project import Project
from app.models.sql.prd_document import PRDDocument
from app.models.sql.agent_output import AgentOutput

__all__ = [
    "Base",
    "Session",
    "Project",
    "PRDDocument",
    "AgentOutput",
]
