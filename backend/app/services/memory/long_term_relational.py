"""
长期记忆-关系型（PostgreSQL）

存储内容：
  - 用户信息
  - 项目信息
  - 会话记录
  - PRD 文档（版本化）
  - 各 Agent 产出快照

使用 SQLAlchemy 2.0 async + asyncpg。
"""
from typing import Optional

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.postgres import AsyncSessionLocal
from app.utils.logger import get_logger

logger = get_logger("long_term_relational")


class LongTermRelationalMemory:
    """长期记忆-关系型服务（PostgreSQL）"""

    def __init__(self):
        self.session_factory = AsyncSessionLocal

    async def _get_session(self) -> AsyncSession:
        return self.session_factory()

    # ═══════════════════════════════════════════
    # 会话管理
    # ═══════════════════════════════════════════

    async def create_session(
        self,
        session_id: str,
        user_id: str,
        project_id: Optional[str] = None,
        user_input: str = "",
    ) -> None:
        """创建会话记录"""
        # TODO Step 4: 实现数据库写入
        # from app.models.sql.session import Session
        # async with self._get_session() as db:
        #     db_session = Session(
        #         id=session_id,
        #         user_id=user_id,
        #         project_id=project_id,
        #         initial_input=user_input,
        #         status="in_progress",
        #     )
        #     db.add(db_session)
        #     await db.commit()
        logger.info("session_created", session_id=session_id, user_id=user_id)

    async def update_session_status(self, session_id: str, status: str) -> None:
        """更新会话状态"""
        # TODO Step 4
        logger.info("session_status_updated", session_id=session_id, status=status)

    async def get_session(self, session_id: str) -> Optional[dict]:
        """获取会话信息"""
        # TODO Step 4
        return None

    async def list_sessions(self, user_id: str, limit: int = 50, offset: int = 0) -> list[dict]:
        """列出用户的会话列表"""
        # TODO Step 4
        return []

    # ═══════════════════════════════════════════
    # PRD 文档
    # ═══════════════════════════════════════════

    async def save_prd_document(
        self,
        session_id: str,
        user_id: str,
        title: str,
        content: str,
        version: str = "1.0",
        project_id: Optional[str] = None,
    ) -> str:
        """保存 PRD 文档，返回文档 ID"""
        # TODO Step 4
        # from app.models.sql.prd_document import PRDDocument
        # import uuid
        # doc_id = str(uuid.uuid4())
        # async with self._get_session() as db:
        #     doc = PRDDocument(
        #         id=doc_id,
        #         session_id=session_id,
        #         user_id=user_id,
        #         project_id=project_id,
        #         title=title,
        #         content=content,
        #         version=version,
        #     )
        #     db.add(doc)
        #     await db.commit()
        # return doc_id
        logger.info("prd_saved", session_id=session_id, title=title)
        return "mock-doc-id"

    async def get_prd_document(self, doc_id: str) -> Optional[dict]:
        """获取 PRD 文档"""
        # TODO Step 4
        return None

    async def get_prd_by_session(self, session_id: str) -> Optional[dict]:
        """根据会话 ID 获取最新 PRD 文档"""
        # TODO Step 4
        return None

    # ═══════════════════════════════════════════
    # Agent 产出快照
    # ═══════════════════════════════════════════

    async def save_agent_output(
        self,
        session_id: str,
        agent_name: str,
        output_data: dict,
        iteration: int = 1,
    ) -> None:
        """保存 Agent 产出快照"""
        # TODO Step 4
        logger.info(
            "agent_output_saved",
            session_id=session_id,
            agent_name=agent_name,
            iteration=iteration,
        )

    async def get_agent_outputs(self, session_id: str) -> list[dict]:
        """获取会话的所有 Agent 产出"""
        # TODO Step 4
        return []


# 全局单例
_long_term_relational: Optional[LongTermRelationalMemory] = None


def get_long_term_relational() -> LongTermRelationalMemory:
    """获取关系型长期记忆服务单例"""
    global _long_term_relational
    if _long_term_relational is None:
        _long_term_relational = LongTermRelationalMemory()
    return _long_term_relational
