"""
HITL（人机回环）节点 - LangGraph 原生 interrupt() 实现

使用 LangGraph 的 interrupt() 函数暂停图执行，
通过 Command(resume=...) 恢复执行。

流程：
  1. 功能Agent执行完毕 → 设置 hitl_pending=True
  2. 协调Agent路由到 hitl 节点
  3. hitl 节点调用 interrupt(payload) 暂停执行
     - payload 包含当前阶段产出，传递给前端展示
  4. 用户通过 API POST /hitl/{session_id}/resolve 提交决策
     - API 调用 graph.invoke(Command(resume=decision), config)
  5. interrupt() 返回用户决策数据
  6. 根据决策：approve（继续）或 revise（回退）
"""
from typing import Any

from langgraph.types import interrupt

from app.orchestration.state import PRDAgentState
from app.utils.logger import get_logger

logger = get_logger("hitl")


# HITL 类型 → 展示名称
HITL_DISPLAY_NAMES = {
    "requirement": "需求澄清结果",
    "competitive": "竞品分析结果",
    "function": "功能拆解结果",
    "technical": "技术评估结果",
    "final": "PRD 终稿",
}

# HITL 类型 → 回退阶段
HITL_ROLLBACK_STAGE = {
    "requirement": "clarify",
    "competitive": "compete",
    "function": "decompose",
    "technical": "evaluate",
    "final": "write",
}

# HITL 类型 → 产出字段名
HITL_OUTPUT_FIELD = {
    "requirement": "requirement",
    "competitive": "competitive_analysis",
    "function": "function_decomposition",
    "technical": "technical_evaluation",
    "final": "prd_draft",
}


def hitl_node(state: PRDAgentState) -> PRDAgentState:
    """
    人机回环节点

    调用 interrupt() 暂停图执行，等待用户通过 API 恢复。
    interrupt() 的参数传递给前端展示，返回值是用户的决策数据。

    用户决策数据格式（通过 Command(resume=...) 传入）：
      {
        "action": "approve" | "revise",
        "feedback": "用户修改意见（revise 时必填）"
      }
    """
    hitl_type = state.get("hitl_type", "requirement")
    display_name = HITL_DISPLAY_NAMES.get(hitl_type, "当前阶段结果")
    output_field = HITL_OUTPUT_FIELD.get(hitl_type)
    data = state.get(output_field) if output_field else None

    logger.info(
        "hitl_interrupt",
        session_id=state.get("session_id"),
        hitl_type=hitl_type,
        display_name=display_name,
    )

    # ═══════════════════════════════════════════
    # 中断执行，等待用户决策
    # payload 传递给调用方（前端展示）
    # 用户通过 Command(resume=decision) 恢复
    # ═══════════════════════════════════════════
    user_decision: dict[str, Any] = interrupt(
        {
            "type": "hitl",
            "hitl_type": hitl_type,
            "display_name": display_name,
            "message": f"请确认{display_name}",
            "data": data,
            "session_id": state.get("session_id"),
        }
    )

    # 用户决策处理
    action = user_decision.get("action", "approve")
    feedback = user_decision.get("feedback", "")

    logger.info(
        "hitl_resume",
        session_id=state.get("session_id"),
        hitl_type=hitl_type,
        action=action,
        has_feedback=bool(feedback),
    )

    if action == "approve":
        # 用户确认通过，清除 HITL 状态，继续下一阶段
        return {
            "hitl_pending": False,
            "hitl_type": None,
            "hitl_user_feedback": None,
        }
    else:
        # 用户要求修改，设置反馈并回退到对应功能Agent
        return {
            "hitl_pending": False,
            "hitl_type": None,
            "hitl_user_feedback": feedback,
            "current_stage": HITL_ROLLBACK_STAGE.get(hitl_type, "clarify"),
        }
