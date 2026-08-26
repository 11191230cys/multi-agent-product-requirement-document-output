"""
协调Agent路由逻辑
根据 State 决定下一个执行节点

路由优先级：
  1. hitl_pending → hitl（等待人工确认）
  2. hitl_user_feedback → 回退到对应功能Agent（用户要求修改）
  3. 按阶段顺序检查产出 → 下一个未完成的功能Agent
  4. 所有产出完成 → export
  5. prd_final 已生成 → END
"""
from typing import Literal

from app.orchestration.state import PRDAgentState


# 路由返回值类型
RouteTarget = Literal[
    "requirement_clarifier",
    "competitive_analyst",
    "function_decomposer",
    "technical_evaluator",
    "prd_writer",
    "hitl",
    "export",
    "__end__",
]


# HITL 类型 → 回退目标节点映射
HITL_FEEDBACK_TARGET = {
    "requirement": "requirement_clarifier",
    "competitive": "competitive_analyst",
    "function": "function_decomposer",
    "technical": "technical_evaluator",
    "final": "prd_writer",
}


def route_after_orchestrator(state: PRDAgentState) -> RouteTarget:
    """
    协调Agent路由函数（条件边）
    根据当前 State 决定下一个执行节点
    """
    # 1. 如果正在等待人工确认 → 路由到 HITL
    if state.get("hitl_pending"):
        return "hitl"

    # 2. 如果有用户反馈（HITL 修改回退）→ 回到对应功能Agent
    if state.get("hitl_user_feedback"):
        return _get_feedback_target(state)

    # 3. 按阶段顺序检查产出，路由到下一个未完成的功能Agent
    if state.get("requirement") is None:
        return "requirement_clarifier"

    if state.get("competitive_analysis") is None:
        return "competitive_analyst"

    if state.get("function_decomposition") is None:
        return "function_decomposer"

    if state.get("technical_evaluation") is None:
        return "technical_evaluator"

    if state.get("prd_draft") is None:
        return "prd_writer"

    # 4. 所有产出完成，生成终稿并导出
    if state.get("prd_final") is None:
        return "export"

    # 5. 全部完成
    return "__end__"


def _get_feedback_target(state: PRDAgentState) -> RouteTarget:
    """根据 HITL 类型确定回退目标节点"""
    hitl_type = state.get("hitl_type")
    return HITL_FEEDBACK_TARGET.get(hitl_type, "requirement_clarifier")
