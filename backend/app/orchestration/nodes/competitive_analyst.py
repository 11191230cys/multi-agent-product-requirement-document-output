"""
竞品分析 Agent 节点（LangGraph Node）

调用 CompetitiveAnalystAgent 执行竞品分析，
产出写入 State.competitive_analysis，非自动模式下触发 HITL。
"""
from app.agents.competitive_analyst import get_competitive_analyst
from app.orchestration.state import PRDAgentState
from app.utils.logger import get_logger

logger = get_logger("node.competitive_analyst")


async def competitive_analyst_node(state: PRDAgentState) -> PRDAgentState:
    """竞品分析 Agent 节点"""
    logger.info(
        "node_start",
        session_id=state.get("session_id"),
        has_feedback=bool(state.get("hitl_user_feedback")),
    )

    try:
        agent = get_competitive_analyst()
        result = await agent.arun(state)

        updates: dict = {
            **result,
            "current_stage": "compete",
        }

    except Exception as e:
        logger.error("agent_failed", error=str(e), session_id=state.get("session_id"))
        updates = {
            "competitive_analysis": {
                "competitors": [],
                "comparison_matrix": {},
                "industry_trends": [],
                "differentiation": [],
                "threats": [f"竞品分析失败: {str(e)}"],
                "references": [],
            },
            "current_stage": "compete",
        }

    if not state.get("auto_mode", False):
        updates["hitl_pending"] = True
        updates["hitl_type"] = "competitive"
        updates["current_stage"] = "hitl"

    if state.get("hitl_user_feedback"):
        updates["hitl_user_feedback"] = None

    logger.info("node_complete", session_id=state.get("session_id"))
    return updates
