"""
人机回环（HITL）API

当 Agent 执行到 HITL 节点时，会调用 interrupt() 暂停执行。
用户通过本接口提交决策，使用 Command(resume=...) 恢复图执行。
"""
from fastapi import APIRouter, HTTPException
from langgraph.types import Command

from app.models.schemas.hitl import HITLResolveRequest, HITLStatusResponse
from app.orchestration.graph import graph
from app.services.memory.short_term import get_short_term_memory
from app.utils.logger import get_logger

router = APIRouter()
logger = get_logger("api_hitl")


@router.get("/{session_id}/status", response_model=HITLStatusResponse, summary="获取 HITL 状态")
async def get_hitl_status(session_id: str):
    """获取当前会话的 HITL 等待状态"""
    memory = get_short_term_memory()
    state = await memory.get_state(session_id)

    if not state:
        raise HTTPException(status_code=404, detail=f"会话 {session_id} 不存在")

    hitl_pending = state.get("hitl_pending", False)
    hitl_type = state.get("hitl_type")

    display_names = {
        "requirement": "需求澄清结果",
        "competitive": "竞品分析结果",
        "function": "功能拆解结果",
        "technical": "技术评估结果",
        "final": "PRD 终稿",
    }

    data_map = {
        "requirement": state.get("requirement"),
        "competitive": state.get("competitive_analysis"),
        "function": state.get("function_decomposition"),
        "technical": state.get("technical_evaluation"),
        "final": state.get("prd_draft"),
    }

    return HITLStatusResponse(
        session_id=session_id,
        pending=hitl_pending,
        hitl_type=hitl_type,
        display_name=display_names.get(hitl_type) if hitl_type else None,
        message=f"请确认{display_names.get(hitl_type, '当前阶段')}" if hitl_pending else None,
        data=data_map.get(hitl_type) if hitl_type else None,
    )


@router.post("/{session_id}/resolve", summary="提交 HITL 决策并恢复执行")
async def resolve_hitl(session_id: str, request: HITLResolveRequest):
    """
    提交 HITL 决策，使用 LangGraph Command(resume=...) 恢复图执行

    - action=approve: 确认通过，继续下一阶段
    - action=revise: 要求修改，回退到对应功能 Agent 重新执行

    恢复执行后，如果再次遇到 HITL，会返回新的等待状态。
    """
    if request.action == "revise" and not request.feedback:
        raise HTTPException(status_code=400, detail="revise 操作必须提供 feedback 修改意见")

    memory = get_short_term_memory()
    state = await memory.get_state(session_id)

    if not state:
        raise HTTPException(status_code=404, detail=f"会话 {session_id} 不存在")

    if not state.get("hitl_pending"):
        raise HTTPException(status_code=400, detail="当前会话没有等待中的 HITL")

    config = {"configurable": {"thread_id": session_id}}

    # 用户决策数据（传递给 interrupt() 的返回值）
    user_decision = {
        "action": request.action,
        "feedback": request.feedback or "",
    }

    try:
        logger.info(
            "hitl_resolve",
            session_id=session_id,
            action=request.action,
            hitl_type=state.get("hitl_type"),
        )

        # ═══════════════════════════════════════════
        # 使用 LangGraph Command(resume=...) 恢复执行
        # resume 的值会作为 interrupt() 的返回值传递给 hitl_node
        # ═══════════════════════════════════════════
        result = await graph.ainvoke(
            Command(resume=user_decision),
            config=config,
        )

        # 保存最终状态
        await memory.save_state(session_id, result)

        logger.info(
            "hitl_resolve_complete",
            session_id=session_id,
            current_stage=result.get("current_stage"),
            hitl_pending=result.get("hitl_pending"),
        )

        return {
            "message": "HITL 决策已处理",
            "session_id": session_id,
            "action": request.action,
            "current_stage": result.get("current_stage"),
            "hitl_pending": result.get("hitl_pending"),
            "hitl_type": result.get("hitl_type"),
            "prd_final": result.get("prd_final") is not None,
        }

    except Exception as e:
        logger.error("hitl_resolve_failed", session_id=session_id, error=str(e))
        raise HTTPException(status_code=500, detail=f"HITL 处理失败: {str(e)}")
