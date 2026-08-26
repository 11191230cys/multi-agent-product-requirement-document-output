"""
功能拆解 Agent 节点（LangGraph Node）

调用 FunctionDecomposerAgent 执行功能拆解，
产出写入 State.function_decomposition，非自动模式下触发 HITL。
"""
from app.agents.function_decomposer import get_function_decomposer
from app.orchestration.state import PRDAgentState
from app.utils.logger import get_logger

logger = get_logger("node.function_decomposer")


async def function_decomposer_node(state: PRDAgentState) -> PRDAgentState:
    """功能拆解 Agent 节点"""
    logger.info(
        "node_start",
        session_id=state.get("session_id"),
        has_feedback=bool(state.get("hitl_user_feedback")),
    )

    try:
        agent = get_function_decomposer()
        result = await agent.arun(state)

        updates: dict = {
            **result,
            "current_stage": "decompose",
        }

    except Exception as e:
        logger.error("agent_failed", error=str(e), session_id=state.get("session_id"))
        updates = {
            "function_decomposition": {
                "modules": [],
                "user_stories": [],
                "priority_matrix": {"P0": [], "P1": [], "P2": []},
                "mvp_scope": [],
                "future_iterations": {},
                "acceptance_criteria": {},
            },
            "current_stage": "decompose",
        }

    if not state.get("auto_mode", False):
        updates["hitl_pending"] = True
        updates["hitl_type"] = "function"
        updates["current_stage"] = "hitl"

    if state.get("hitl_user_feedback"):
        updates["hitl_user_feedback"] = None

    logger.info("node_complete", session_id=state.get("session_id"))
    return updates
