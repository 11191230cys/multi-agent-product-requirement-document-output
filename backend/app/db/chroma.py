"""
ChromaDB 连接管理
用于长期记忆-向量检索：RAG 语义搜索
"""
from typing import Optional

import chromadb
from chromadb.api import ClientAPI

from app.config import settings

# ChromaDB 客户端
_client: Optional[ClientAPI] = None


def init_chroma() -> None:
    """初始化 ChromaDB 连接"""
    global _client
    _client = chromadb.HttpClient(
        host=settings.chroma.host,
        port=settings.chroma.port,
    )
    # 心跳检测
    _client.heartbeat()


def get_chroma_client() -> ClientAPI:
    """获取 ChromaDB 客户端"""
    if _client is None:
        raise RuntimeError("ChromaDB 未初始化，请先调用 init_chroma()")
    return _client


def get_or_create_collection(name: str):
    """获取或创建集合"""
    client = get_chroma_client()
    full_name = f"{settings.chroma.collection_prefix}_{name}"
    return client.get_or_create_collection(name=full_name)


# ── 预设集合 ──
COLLECTIONS = {
    "requirements": "requirements",        # 需求知识库
    "competitors": "competitors",          # 竞品知识库
    "prd_templates": "prd_templates",      # PRD 模板库
    "historical_prd": "historical_prd",    # 历史 PRD 文档
}
