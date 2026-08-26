"""
长期记忆-知识图谱（Neo4j）

存储内容：
  - 需求节点（Requirement）
  - 功能节点（Function）
  - 模块节点（Module）
  - PRD 节点（PRD）
  - 关系：HAS_FUNCTION, DEPENDS_ON, CONTAINS, INCLUDES

用于跨项目的需求-功能关联分析和知识复用。
"""
from typing import Optional

from app.db.neo4j import get_neo4j_driver
from app.utils.logger import get_logger

logger = get_logger("long_term_graph")


class LongTermGraphMemory:
    """长期记忆-知识图谱服务（Neo4j）"""

    def __init__(self):
        self.driver = get_neo4j_driver()

    # ═══════════════════════════════════════════
    # 节点操作
    # ═══════════════════════════════════════════

    def upsert_requirement(self, requirement_id: str, data: dict) -> None:
        """创建或更新需求节点"""
        with self.driver.session() as session:
            session.execute_write(self._upsert_node, "Requirement", requirement_id, data)
        logger.debug("requirement_upserted", id=requirement_id)

    def upsert_function(self, function_id: str, data: dict) -> None:
        """创建或更新功能节点"""
        with self.driver.session() as session:
            session.execute_write(self._upsert_node, "Function", function_id, data)
        logger.debug("function_upserted", id=function_id)

    def upsert_module(self, module_id: str, data: dict) -> None:
        """创建或更新模块节点"""
        with self.driver.session() as session:
            session.execute_write(self._upsert_node, "Module", module_id, data)
        logger.debug("module_upserted", id=module_id)

    def upsert_prd(self, prd_id: str, data: dict) -> None:
        """创建或更新 PRD 节点"""
        with self.driver.session() as session:
            session.execute_write(self._upsert_node, "PRD", prd_id, data)
        logger.debug("prd_upserted", id=prd_id)

    @staticmethod
    def _upsert_node(tx, label: str, node_id: str, data: dict) -> None:
        """通用节点 UPSERT"""
        # 过滤掉 None 值
        clean_data = {k: v for k, v in data.items() if v is not None}
        tx.run(
            f"MERGE (n:{label} {{id: $id}}) SET n += $data",
            id=node_id,
            data=clean_data,
        )

    # ═══════════════════════════════════════════
    # 关系操作
    # ═══════════════════════════════════════════

    def create_relation(self, source_id: str, target_id: str, rel_type: str, props: Optional[dict] = None) -> None:
        """创建节点间关系"""
        with self.driver.session() as session:
            session.execute_write(
                self._create_relation,
                source_id,
                target_id,
                rel_type,
                props or {},
            )
        logger.debug("relation_created", source=source_id, target=target_id, type=rel_type)

    @staticmethod
    def _create_relation(tx, source_id: str, target_id: str, rel_type: str, props: dict) -> None:
        query = f"""
        MATCH (a {{id: $source_id}}), (b {{id: $target_id}})
        MERGE (a)-[r:{rel_type}]->(b)
        SET r += $props
        """
        tx.run(query, source_id=source_id, target_id=target_id, props=props)

    # ═══════════════════════════════════════════
    # 查询操作
    # ═══════════════════════════════════════════

    def find_related_functions(self, requirement_id: str) -> list[dict]:
        """查找与需求关联的功能"""
        with self.driver.session() as session:
            result = session.run(
                """
                MATCH (r:Requirement {id: $id})-[:HAS_FUNCTION]->(f:Function)
                RETURN f
                """,
                id=requirement_id,
            )
            return [record["f"] for record in result]

    def find_similar_requirements(self, keywords: list[str], limit: int = 10) -> list[dict]:
        """根据关键词查找相似需求"""
        # 简单实现：按名称模糊匹配
        with self.driver.session() as session:
            result = session.run(
                """
                MATCH (r:Requirement)
                WHERE any(kw IN $keywords WHERE r.name CONTAINS kw OR r.description CONTAINS kw)
                RETURN r LIMIT $limit
                """,
                keywords=keywords,
                limit=limit,
            )
            return [record["r"] for record in result]

    # ═══════════════════════════════════════════
    # 批量保存 PRD 图谱
    # ═══════════════════════════════════════════

    def save_prd_graph(self, session_id: str, state: dict) -> None:
        """
        保存完整 PRD 知识图谱
        将 state 中的需求、功能、模块等信息写入 Neo4j
        """
        # TODO Step 4: 完整实现
        # 1. 创建 PRD 节点
        # 2. 创建需求节点，建立 PRD-INCLUDES->Requirement
        # 3. 创建功能节点，建立 Requirement-HAS_FUNCTION->Function
        # 4. 创建模块节点，建立 Module-CONTAINS->Function
        # 5. 建立功能间依赖关系 Function-DEPENDS_ON->Function
        logger.info("prd_graph_saved", session_id=session_id)


# 全局单例
_long_term_graph: Optional[LongTermGraphMemory] = None


def get_long_term_graph() -> LongTermGraphMemory:
    """获取图谱长期记忆服务单例"""
    global _long_term_graph
    if _long_term_graph is None:
        _long_term_graph = LongTermGraphMemory()
    return _long_term_graph
