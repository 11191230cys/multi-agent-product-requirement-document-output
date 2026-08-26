"""
会话管理 API
"""
import uuid
from typing import Optional

from fastapi import APIRouter, HTTPException, Query

from app.models.schemas.session import (
    CreateSessionRequest,
    SessionResponse,
    SessionListResponse,
    SessionStateResponse,
)
from app.orchestration.state import create_initial_state
from app.services.memory.short_term import get_short_term_memory
from app.utils.logger import get_logger

router = APIRouter()
logger = get_logger("api_sessions")


@router.post("", response_model=SessionResponse, summary="创建会话")
async def create_session(request: CreateSessionRequest):
    """
    创建新的 PRD 生成会话

    - 生成唯一 session_id
    - 初始化 LangGraph State
    - 保存到 Redis 短期记忆
    """
    session_id = str(uuid.uuid4())

    # 创建初始状态
    state = create_initial_state(
        session_id=session_id,
        user_id=request.user_id,
        user_input=request.user_input,
        project_id=request.project_id,
        auto_mode=request.auto_mode,
    )

    # 保存到 Redis
    memory = get_short_term_memory()
    await memory.save_state(session_id, state)
    await memory.append_message(session_id, "user", request.user_input)

    logger.info("session_created", session_id=session_id, user_id=request.user_id)

    return SessionResponse(
        id=session_id,
        user_id=request.user_id,
        project_id=request.project_id,
        title=request.user_input[:50],
        status="in_progress",
        current_stage="init",
        auto_mode=request.auto_mode,
    )


@router.get("", response_model=SessionListResponse, summary="获取会话列表")
async def list_sessions(
    user_id: str = Query(..., description="用户ID"),
    limit: int = Query(50, ge=1, le=200),
    offset: int = Query(0, ge=0),
):
    """获取用户的会话列表（Step 2: 从 Redis 获取，Step 4: 从 PostgreSQL 获取）"""
    memory = get_short_term_memory()
    session_ids = await memory.list_sessions(user_id)

    # 简单分页
    total = len(session_ids)
    paged_ids = session_ids[offset : offset + limit]

    items = []
    for sid in paged_ids:
        state = await memory.get_state(sid)
        if state:
            items.append(
                SessionResponse(
                    id=sid,
                    user_id=state.get("user_id", user_id),
                    project_id=state.get("project_id"),
                    title=state.get("user_input", "")[:50],
                    status="in_progress" if state.get("current_stage") != "done" else "completed",
                    current_stage=state.get("current_stage", "init"),
                    auto_mode=state.get("auto_mode", False),
                )
            )

    return SessionListResponse(items=items, total=total, limit=limit, offset=offset)


@router.get("/{session_id}", response_model=SessionStateResponse, summary="获取会话状态")
async def get_session(session_id: str):
    """获取会话的完整状态，包括各阶段产出"""
    memory = get_short_term_memory()
    state = await memory.get_state(session_id)

    if not state:
        raise HTTPException(status_code=404, detail=f"会话 {session_id} 不存在")

    messages = await memory.get_messages(session_id)

    return SessionStateResponse(
        session_id=session_id,
        current_stage=state.get("current_stage", "init"),
        hitl_pending=state.get("hitl_pending", False),
        hitl_type=state.get("hitl_type"),
        requirement=state.get("requirement"),
        competitive_analysis=state.get("competitive_analysis"),
        function_decomposition=state.get("function_decomposition"),
        technical_evaluation=state.get("technical_evaluation"),
        prd_draft=state.get("prd_draft"),
        prd_final=state.get("prd_final"),
        messages=messages,
    )


@router.delete("/{session_id}", summary="删除会话")
async def delete_session(session_id: str):
    """删除会话及其所有数据"""
    memory = get_short_term_memory()
    exists = await memory.session_exists(session_id)

    if not exists:
        raise HTTPException(status_code=404, detail=f"会话 {session_id} 不存在")

    await memory.delete_state(session_id)
    await memory.clear_messages(session_id)
    await memory.clear_hitl(session_id)

    logger.info("session_deleted", session_id=session_id)
    return {"message": "会话已删除", "session_id": session_id}
