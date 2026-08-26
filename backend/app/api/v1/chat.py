"""
对话交互 API

提供两种执行模式：
  1. POST /chat/{session_id}/run: 同步执行，返回最终状态
  2. POST /chat/{session_id}/stream: 流式执行（SSE），实时推送节点输出

支持多轮对话：用户可以在任何时候发送新消息，系统会追加消息后继续执行。
"""
from fastapi import APIRouter, HTTPException
from fastapi.responses import StreamingResponse

from app.models.schemas.session import SendMessageRequest, SessionStateResponse
from app.orchestration.state import create_initial_state
from app.services.graph_runner import get_graph_runner
from app.services.memory.short_term import get_short_term_memory
from app.utils.logger import get_logger

router = APIRouter()
logger = get_logger("api_chat")


@router.post("/{session_id}/run", response_model=SessionStateResponse, summary="同步执行 Agent")
async def run_agent(session_id: str, request: SendMessageRequest):
    """
    同步执行 Agent（等待完成后返回最终状态）

    支持多轮对话：
      - 如果是首次执行，创建初始状态
      - 如果是后续轮次，追加用户消息到现有状态后重新执行
    """
    memory = get_short_term_memory()
    runner = get_graph_runner()

    existing_state = await memory.get_state(session_id)

    if existing_state:
        # 多轮对话：追加用户消息
        existing_state["user_input"] = request.content
        existing_state["messages"].append({
            "role": "user",
            "content": request.content,
        })
        await memory.append_message(session_id, "user", request.content)

        # 如果之前在等待 HITL，不应该直接 run（应该用 HITL resolve）
        if existing_state.get("hitl_pending"):
            raise HTTPException(
                status_code=400,
                detail="当前会话正在等待人工确认，请使用 /hitl/{session_id}/resolve 接口处理",
            )

        # 继续执行（从当前状态继续）
        result = await runner.run(session_id, initial_state=existing_state)
    else:
        # 首次执行：创建初始状态
        state = create_initial_state(
            session_id=session_id,
            user_id=request.user_id,
            user_input=request.content,
        )
        await memory.save_state(session_id, state)
        await memory.append_message(session_id, "user", request.content)

        result = await runner.run(session_id, initial_state=state)

    return _build_response(session_id, result)


@router.post("/{session_id}/stream", summary="流式执行 Agent（SSE）")
async def stream_agent(session_id: str, request: SendMessageRequest):
    """
    流式执行 Agent（Server-Sent Events）

    实时推送每个节点的输出，格式：
      data: {"node": "requirement_clarifier", "state": {...}}

    最后推送：
      data: [DONE]
    """
    memory = get_short_term_memory()
    runner = get_graph_runner()

    existing_state = await memory.get_state(session_id)

    if existing_state:
        existing_state["user_input"] = request.content
        existing_state["messages"].append({"role": "user", "content": request.content})
        await memory.append_message(session_id, "user", request.content)

        if existing_state.get("hitl_pending"):
            raise HTTPException(
                status_code=400,
                detail="当前会话正在等待人工确认，请使用 /hitl/{session_id}/resolve 接口处理",
            )

        initial_state = existing_state
    else:
        initial_state = create_initial_state(
            session_id=session_id,
            user_id=request.user_id,
            user_input=request.content,
        )
        await memory.save_state(session_id, initial_state)
        await memory.append_message(session_id, "user", request.content)

    async def event_generator():
        import json
        try:
            async for event in runner.run_stream(session_id, initial_state=initial_state):
                yield f"data: {json.dumps(event, ensure_ascii=False)}\n\n"
            yield "data: [DONE]\n\n"
        except Exception as e:
            yield f"data: {json.dumps({'error': str(e)}, ensure_ascii=False)}\n\n"
            yield "data: [DONE]\n\n"

    return StreamingResponse(
        event_generator(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no",
        },
    )


def _build_response(session_id: str, state: dict) -> SessionStateResponse:
    """构建会话状态响应"""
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
        messages=state.get("messages", []),
    )
