"""
PRD 文档 API
"""
import os
from fastapi import APIRouter, HTTPException
from fastapi.responses import PlainTextResponse, FileResponse

from app.models.schemas.prd import PRDExportRequest
from app.services.memory.short_term import get_short_term_memory
from app.utils.logger import get_logger

router = APIRouter()
logger = get_logger("api_prd")

EXPORT_DIR = os.environ.get("PRD_EXPORT_DIR", "/app/exports")


@router.get("/{session_id}", summary="获取 PRD 文档内容")
async def get_prd(session_id: str):
    """获取会话生成的 PRD 文档内容"""
    memory = get_short_term_memory()
    state = await memory.get_state(session_id)

    if not state:
        raise HTTPException(status_code=404, detail=f"会话 {session_id} 不存在")

    prd_content = state.get("prd_final") or state.get("prd_draft")

    if not prd_content:
        raise HTTPException(status_code=404, detail="PRD 文档尚未生成")

    return {
        "session_id": session_id,
        "title": "产品需求文档",
        "content": prd_content,
        "word_count": len(prd_content),
        "is_final": state.get("prd_final") is not None,
    }


@router.get("/{session_id}/export", summary="导出 PRD 文档")
async def export_prd(
    session_id: str,
    format: str = "markdown",
):
    """
    导出 PRD 文档

    - format=markdown: 返回 Markdown 文本
    - format=file: 下载 .md 文件
    """
    memory = get_short_term_memory()
    state = await memory.get_state(session_id)

    if not state:
        raise HTTPException(status_code=404, detail=f"会话 {session_id} 不存在")

    prd_content = state.get("prd_final") or state.get("prd_draft")

    if not prd_content:
        raise HTTPException(status_code=404, detail="PRD 文档尚未生成")

    if format == "file":
        # 写入临时文件并返回下载
        os.makedirs(EXPORT_DIR, exist_ok=True)
        file_path = os.path.join(EXPORT_DIR, f"{session_id}.md")
        with open(file_path, "w", encoding="utf-8") as f:
            f.write(prd_content)
        return FileResponse(
            path=file_path,
            filename=f"PRD_{session_id[:8]}.md",
            media_type="text/markdown",
        )
    else:
        # 默认返回 Markdown 文本
        return PlainTextResponse(content=prd_content, media_type="text/markdown")


@router.get("/{session_id}/agent-outputs", summary="获取各 Agent 产出")
async def get_agent_outputs(session_id: str):
    """获取会话中各 Agent 的完整产出数据"""
    memory = get_short_term_memory()
    state = await memory.get_state(session_id)

    if not state:
        raise HTTPException(status_code=404, detail=f"会话 {session_id} 不存在")

    return {
        "session_id": session_id,
        "requirement": state.get("requirement"),
        "competitive_analysis": state.get("competitive_analysis"),
        "function_decomposition": state.get("function_decomposition"),
        "technical_evaluation": state.get("technical_evaluation"),
        "prd_draft": state.get("prd_draft"),
        "prd_final": state.get("prd_final"),
    }
