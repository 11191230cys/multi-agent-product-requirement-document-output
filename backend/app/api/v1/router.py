"""
API v1 总路由
"""
from fastapi import APIRouter

from app.api.v1 import sessions, chat, hitl, prd

api_router = APIRouter()

api_router.include_router(sessions.router, prefix="/sessions", tags=["会话管理"])
api_router.include_router(chat.router, prefix="/chat", tags=["对话交互"])
api_router.include_router(hitl.router, prefix="/hitl", tags=["人机回环"])
api_router.include_router(prd.router, prefix="/prd", tags=["PRD文档"])
