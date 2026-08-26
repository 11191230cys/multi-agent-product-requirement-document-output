"""
导出节点

职责：
  - 将 PRD 初稿标记为终稿
  - 写入 PostgreSQL（prd_documents 表）
  - 生成导出文件（Markdown / Word）
  - 写入 Neo4j 知识图谱（需求-功能关系）
  - 写入 ChromaDB 向量库（供未来 RAG 检索）

Step 2: 骨架实现（标记终稿 + 日志）
Step 4: 完整实现（数据库写入 + 文件生成 + 图谱/向量写入）
"""
import os

from app.orchestration.state import PRDAgentState
from app.utils.logger import get_logger

logger = get_logger("export")

# 导出文件目录
EXPORT_DIR = os.environ.get("PRD_EXPORT_DIR", "/app/exports")


def export_node(state: PRDAgentState) -> PRDAgentState:
    """
    导出 PRD 文档

    Step 2: 标记终稿 + 写入本地文件
    Step 4: 完整实现（数据库 + 图谱 + 向量）
    """
    logger.info("export_start", session_id=state.get("session_id"))

    prd_content = state.get("prd_draft", "# PRD 文档\n\n（暂无内容）")
    session_id = state.get("session_id", "unknown")

    # TODO Step 4: 写入 PostgreSQL
    # from app.services.memory.long_term_relational import LongTermRelationalMemory
    # ltm = LongTermRelationalMemory()
    # await ltm.save_prd_document(state, prd_content)

    # TODO Step 4: 写入 Neo4j 知识图谱
    # from app.services.memory.long_term_graph import LongTermGraphMemory
    # gm = LongTermGraphMemory()
    # await gm.save_prd_graph(state)

    # TODO Step 4: 写入 ChromaDB 向量库
    # from app.services.memory.long_term_vector import LongTermVectorMemory
    # vm = LongTermVectorMemory()
    # await vm.upsert_prd(session_id, prd_content)

    # Step 2: 写入本地 Markdown 文件
    try:
        os.makedirs(EXPORT_DIR, exist_ok=True)
        file_path = os.path.join(EXPORT_DIR, f"{session_id}.md")
        with open(file_path, "w", encoding="utf-8") as f:
            f.write(prd_content)
        logger.info("export_file_written", path=file_path)
    except Exception as e:
        logger.error("export_file_failed", error=str(e))

    logger.info("export_done", session_id=session_id)

    return {
        "prd_final": prd_content,
        "current_stage": "done",
        "metadata": {
            **state.get("metadata", {}),
            "exported_at": __import__("datetime").datetime.now(
                __import__("datetime").timezone.utc
            ).isoformat(),
        },
    }
