"""
长期记忆-向量检索（ChromaDB）

存储内容：
  - 历史需求文档（requirements 集合）
  - 竞品分析资料（competitors 集合）
  - PRD 模板（prd_templates 集合）
  - 历史 PRD 全文（historical_prd 集合）

用于 RAG 语义检索，为各 Agent 提供上下文参考。
"""
from typing import Optional

from app.db.chroma import get_or_create_collection, COLLECTIONS
from app.utils.logger import get_logger

logger = get_logger("long_term_vector")


class LongTermVectorMemory:
    """长期记忆-向量检索服务（ChromaDB）"""

    def __init__(self):
        # 预初始化所有集合
        self.collections = {
            name: get_or_create_collection(coll_name)
            for name, coll_name in COLLECTIONS.items()
        }

    # ═══════════════════════════════════════════
    # 写入操作
    # ═══════════════════════════════════════════

    def upsert(
        self,
        collection_name: str,
        doc_id: str,
        content: str,
        metadata: Optional[dict] = None,
    ) -> None:
        """
        写入或更新向量文档

        Args:
            collection_name: 集合名称（COLLECTIONS 中的 key）
            doc_id: 文档唯一 ID
            content: 文档文本内容
            metadata: 元数据
        """
        if collection_name not in self.collections:
            raise ValueError(f"Unknown collection: {collection_name}")

        coll = self.collections[collection_name]
        coll.upsert(
            ids=[doc_id],
            documents=[content],
            metadatas=[metadata or {}],
        )
        logger.debug(
            "vector_upserted",
            collection=collection_name,
            doc_id=doc_id,
        )

    def delete(self, collection_name: str, doc_id: str) -> None:
        """删除向量文档"""
        if collection_name not in self.collections:
            raise ValueError(f"Unknown collection: {collection_name}")

        coll = self.collections[collection_name]
        coll.delete(ids=[doc_id])
        logger.debug("vector_deleted", collection=collection_name, doc_id=doc_id)

    # ═══════════════════════════════════════════
    # 检索操作
    # ═══════════════════════════════════════════

    def query(
        self,
        collection_name: str,
        query_text: str,
        n_results: int = 5,
        where: Optional[dict] = None,
    ) -> dict:
        """
        语义检索

        Args:
            collection_name: 集合名称
            query_text: 查询文本
            n_results: 返回结果数量
            where: 元数据过滤条件

        Returns:
            {
                "ids": [...],
                "documents": [...],
                "metadatas": [...],
                "distances": [...]
            }
        """
        if collection_name not in self.collections:
            raise ValueError(f"Unknown collection: {collection_name}")

        coll = self.collections[collection_name]
        results = coll.query(
            query_texts=[query_text],
            n_results=n_results,
            where=where,
        )

        # Chroma 返回的是列表的列表（因为支持批量查询），取第一个
        return {
            "ids": results.get("ids", [[]])[0],
            "documents": results.get("documents", [[]])[0],
            "metadatas": results.get("metadatas", [[]])[0],
            "distances": results.get("distances", [[]])[0],
        }

    # ═══════════════════════════════════════════
    # 便捷方法：各 Agent 的 RAG 检索
    # ═══════════════════════════════════════════

    def search_similar_requirements(self, query: str, n_results: int = 5) -> dict:
        """检索相似需求（供需求澄清 Agent 使用）"""
        return self.query("requirements", query, n_results)

    def search_competitor_info(self, query: str, n_results: int = 5) -> dict:
        """检索竞品信息（供竞品分析 Agent 使用）"""
        return self.query("competitors", query, n_results)

    def search_prd_templates(self, query: str, n_results: int = 3) -> dict:
        """检索 PRD 模板（供 PRD 撰写 Agent 使用）"""
        return self.query("prd_templates", query, n_results)

    def search_historical_prd(self, query: str, n_results: int = 5) -> dict:
        """检索历史 PRD（供所有 Agent 参考）"""
        return self.query("historical_prd", query, n_results)

    # ═══════════════════════════════════════════
    # 批量保存 PRD 到向量库
    # ═══════════════════════════════════════════

    def save_prd_to_vector(self, session_id: str, prd_content: str, metadata: Optional[dict] = None) -> None:
        """将 PRD 文档保存到历史 PRD 向量库"""
        self.upsert(
            collection_name="historical_prd",
            doc_id=session_id,
            content=prd_content,
            metadata=metadata or {"session_id": session_id},
        )
        logger.info("prd_saved_to_vector", session_id=session_id)


# 全局单例
_long_term_vector: Optional[LongTermVectorMemory] = None


def get_long_term_vector() -> LongTermVectorMemory:
    """获取向量长期记忆服务单例"""
    global _long_term_vector
    if _long_term_vector is None:
        _long_term_vector = LongTermVectorMemory()
    return _long_term_vector
