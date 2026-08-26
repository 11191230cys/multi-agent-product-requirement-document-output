"""
协调Agent节点 (Orchestrator)

职责：
  - 状态管理：更新时间戳、记录阶段
  - 日志记录：跟踪路由决策
  - 不调用 LLM：纯逻辑节点，路由决策由条件边函数处理
"""
from datetime import datetime, timezone

from app.orchestration.state import PRDAgentState
from app.utils.logger import get_logger

logger = get_logger("orchestrator")


def orchestrator_node(state: PRDAgentState) -> PRDAgentState:
    """
    协调Agent节点

    实际路由逻辑在 edges/router.py 的 route_after_orchestrator 中。
    本节点负责：
      - 更新时间戳
      - 记录路由日志
      - 清理已消费的临时状态
    """
    now = datetime.now(timezone.utc).isoformat()

    logger.info(
        "orchestrator_routing",
        session_id=state.get("session_id"),
        current_stage=state.get("current_stage"),
        hitl_pending=state.get("hitl_pending"),
        has_feedback=bool(state.get("hitl_user_feedback")),
        requirement_done=state.get("requirement") is not None,
        competitive_done=state.get("competitive_analysis") is not None,
        function_done=state.get("function_decomposition") is not None,
        technical_done=state.get("technical_evaluation") is not None,
        prd_draft_done=state.get("prd_draft") is not None,
    )

    return {
        "updated_at": now,
    }
