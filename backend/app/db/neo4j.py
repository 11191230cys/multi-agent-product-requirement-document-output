"""
Neo4j 连接管理
用于长期记忆-知识图谱：需求-功能-模块关联关系
"""
from typing import Optional

from neo4j import GraphDatabase, Driver

from app.config import settings

# Neo4j 驱动
_driver: Optional[Driver] = None


def init_neo4j() -> None:
    """初始化 Neo4j 连接"""
    global _driver
    _driver = GraphDatabase.driver(
        settings.neo4j.uri,
        auth=(settings.neo4j.user, settings.neo4j.password),
    )
    # 验证连接
    with _driver.session() as session:
        session.run("RETURN 1")


def close_neo4j() -> None:
    """关闭 Neo4j 连接"""
    global _driver
    if _driver:
        _driver.close()
        _driver = None


def get_neo4j_driver() -> Driver:
    """获取 Neo4j 驱动"""
    if _driver is None:
        raise RuntimeError("Neo4j 未初始化，请先调用 init_neo4j()")
    return _driver


# ── 图谱操作封装（Step 2 实现）──

def create_requirement_node(tx, requirement_id: str, data: dict) -> None:
    """创建需求节点"""
    tx.run(
        "MERGE (r:Requirement {id: $id}) SET r += $data",
        id=requirement_id, data=data,
    )


def create_function_node(tx, function_id: str, data: dict) -> None:
    """创建功能节点"""
    tx.run(
        "MERGE (f:Function {id: $id}) SET f += $data",
        id=function_id, data=data,
    )


def create_relation(tx, source_id: str, target_id: str, rel_type: str) -> None:
    """创建节点间关系"""
    query = f"""
    MATCH (a {{id: $source_id}}), (b {{id: $target_id}})
    MERGE (a)-[r:{rel_type}]->(b)
    """
    tx.run(query, source_id=source_id, target_id=target_id)
