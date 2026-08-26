"""
技术评估 Agent 节点（LangGraph Node）

调用 TechnicalEvaluatorAgent 执行技术评估，
产出写入 State.technical_evaluation，非自动模式下触发 HITL。
"""
from app.agents.technical_evaluator import get_technical_evaluator
from app.orchestration.state import PRDAgentState
from app.utils.logger import get_logger

logger = get_logger("node.technical_evaluator")


async def technical_evaluator_node(state: PRDAgentState) -> PRDAgentState:
    """技术评估 Agent 节点"""
    logger.info(
        "node_start",
        session_id=state.get("session_id"),
        has_feedback=bool(state.get("hitl_user_feedback")),
    )

    try:
        agent = get_technical_evaluator()
        result = await agent.arun(state)

        updates: dict = {
            **result,
            "current_stage": "evaluate",
        }

    except Exception as e:
        logger.error("agent_failed", error=str(e), session_id=state.get("session_id"))
        updates = {
            "technical_evaluation": {
                "feasibility": {"overall": "未知", "overall_score": 0, "modules": {}},
                "architecture_proposal": {},
                "api_boundaries": [],
                "dependencies": {"internal": [], "external": [], "third_party": []},
                "risks": [{"level": "高", "description": f"技术评估失败: {str(e)}", "mitigation": "重试"}],
                "tech_stack_suggestion": [],
                "estimation": {},
            },
            "current_stage": "evaluate",
        }

    if not state.get("auto_mode", False):
        updates["hitl_pending"] = True
        updates["hitl_type"] = "technical"
        updates["current_stage"] = "hitl"

    if state.get("hitl_user_feedback"):
        updates["hitl_user_feedback"] = None

    logger.info("node_complete", session_id=state.get("session_id"))
    return updates
