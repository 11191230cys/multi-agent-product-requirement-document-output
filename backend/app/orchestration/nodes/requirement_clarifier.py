"""
需求澄清 Agent 节点（LangGraph Node）

调用 RequirementClarifierAgent 执行需求澄清，
产出写入 State.requirement，非自动模式下触发 HITL。
"""
from app.agents.requirement_clarifier import get_requirement_clarifier
from app.orchestration.state import PRDAgentState
from app.utils.logger import get_logger

logger = get_logger("node.requirement_clarifier")


async def requirement_clarifier_node(state: PRDAgentState) -> PRDAgentState:
    """需求澄清 Agent 节点"""
    logger.info(
        "node_start",
        session_id=state.get("session_id"),
        has_feedback=bool(state.get("hitl_user_feedback")),
    )

    try:
        # 调用真实 Agent
        agent = get_requirement_clarifier()
        result = await agent.arun(state)

        # 合并产出到更新字典
        updates: dict = {
            **result,
            "current_stage": "clarify",
        }

    except Exception as e:
        # LLM 调用失败时的降级：返回空产出，记录错误
        logger.error("agent_failed", error=str(e), session_id=state.get("session_id"))
        updates = {
            "requirement": {
                "product_name": "需求澄清失败",
                "target_users": [],
                "core_pain_points": [],
                "usage_scenarios": [],
                "product_goals": [],
                "scope_boundary": {"included": [], "excluded": []},
                "assumptions": [f"需求澄清失败: {str(e)}"],
                "raw_clarification": state.get("user_input", ""),
            },
            "current_stage": "clarify",
        }

    # 非自动模式下触发 HITL
    if not state.get("auto_mode", False):
        updates["hitl_pending"] = True
        updates["hitl_type"] = "requirement"
        updates["current_stage"] = "hitl"

    # 清除已消费的用户反馈
    if state.get("hitl_user_feedback"):
        updates["hitl_user_feedback"] = None

    logger.info("node_complete", session_id=state.get("session_id"))
    return updates
