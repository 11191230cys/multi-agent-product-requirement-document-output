"""
PRD 撰写 Agent 节点（LangGraph Node）

调用 PRDWriterAgent 汇总各阶段产出生成 PRD 文档，
产出写入 State.prd_draft，非自动模式下触发 HITL（终稿确认）。
"""
from app.agents.prd_writer import get_prd_writer
from app.orchestration.state import PRDAgentState
from app.utils.logger import get_logger

logger = get_logger("node.prd_writer")


async def prd_writer_node(state: PRDAgentState) -> PRDAgentState:
    """PRD 撰写 Agent 节点"""
    logger.info(
        "node_start",
        session_id=state.get("session_id"),
        has_feedback=bool(state.get("hitl_user_feedback")),
    )

    try:
        agent = get_prd_writer()
        result = await agent.arun(state)

        updates: dict = {
            **result,
            "current_stage": "write",
        }

    except Exception as e:
        logger.error("agent_failed", error=str(e), session_id=state.get("session_id"))
        # 降级：使用简单的 PRD 模板
        requirement = state.get("requirement") or {}
        fallback_prd = f"""# {requirement.get('product_name', '产品需求文档')}

> 文档生成遇到问题，以下是基础信息汇总。

## 产品概述
- 目标用户: {', '.join(requirement.get('target_users', []))}
- 核心痛点: {', '.join(requirement.get('core_pain_points', []))}

## 错误信息
{str(e)}
"""
        updates = {
            "prd_draft": fallback_prd,
            "current_stage": "write",
        }

    if not state.get("auto_mode", False):
        updates["hitl_pending"] = True
        updates["hitl_type"] = "final"
        updates["current_stage"] = "hitl"

    if state.get("hitl_user_feedback"):
        updates["hitl_user_feedback"] = None

    logger.info("node_complete", session_id=state.get("session_id"))
    return updates
