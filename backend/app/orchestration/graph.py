"""
LangGraph 图定义
PRD 多 Agent 系统的核心编排图

节点：
  - orchestrator: 协调Agent（路由中枢）
  - requirement_clarifier: 需求澄清
  - competitive_analyst: 竞品分析
  - function_decomposer: 功能拆解
  - technical_evaluator: 技术评估
  - prd_writer: PRD撰写
  - hitl: 人机回环（interrupt）
  - export: 导出
"""
from langgraph.graph import StateGraph, END
from langgraph.checkpoint.memory import MemorySaver

from app.orchestration.state import PRDAgentState
from app.orchestration.nodes.orchestrator import orchestrator_node
from app.orchestration.nodes.requirement_clarifier import requirement_clarifier_node
from app.orchestration.nodes.competitive_analyst import competitive_analyst_node
from app.orchestration.nodes.function_decomposer import function_decomposer_node
from app.orchestration.nodes.technical_evaluator import technical_evaluator_node
from app.orchestration.nodes.prd_writer import prd_writer_node
from app.orchestration.nodes.hitl import hitl_node
from app.orchestration.nodes.export import export_node
from app.orchestration.edges.router import route_after_orchestrator


# ═══════════════════════════════════════════
# 节点名称常量
# ═══════════════════════════════════════════
class NodeNames:
    ORCHESTRATOR = "orchestrator"
    REQUIREMENT_CLARIFIER = "requirement_clarifier"
    COMPETITIVE_ANALYST = "competitive_analyst"
    FUNCTION_DECOMPOSER = "function_decomposer"
    TECHNICAL_EVALUATOR = "technical_evaluator"
    PRD_WRITER = "prd_writer"
    HITL = "hitl"
    EXPORT = "export"


def build_graph():
    """
    构建 PRD Agent LangGraph 图

    流程：
      START → orchestrator → (条件路由) → 功能Agent → orchestrator → ...
      功能Agent完成后 → orchestrator → hitl(非自动模式) → orchestrator → 下一阶段
      所有阶段完成 → export → END
    """
    # 创建状态图
    graph = StateGraph(PRDAgentState)

    # ── 注册所有节点 ──
    graph.add_node(NodeNames.ORCHESTRATOR, orchestrator_node)
    graph.add_node(NodeNames.REQUIREMENT_CLARIFIER, requirement_clarifier_node)
    graph.add_node(NodeNames.COMPETITIVE_ANALYST, competitive_analyst_node)
    graph.add_node(NodeNames.FUNCTION_DECOMPOSER, function_decomposer_node)
    graph.add_node(NodeNames.TECHNICAL_EVALUATOR, technical_evaluator_node)
    graph.add_node(NodeNames.PRD_WRITER, prd_writer_node)
    graph.add_node(NodeNames.HITL, hitl_node)
    graph.add_node(NodeNames.EXPORT, export_node)

    # ── 入口点 ──
    graph.set_entry_point(NodeNames.ORCHESTRATOR)

    # ── 协调Agent → 条件边 → 各功能Agent / HITL / 导出 / 结束 ──
    graph.add_conditional_edges(
        NodeNames.ORCHESTRATOR,
        route_after_orchestrator,
        {
            NodeNames.REQUIREMENT_CLARIFIER: NodeNames.REQUIREMENT_CLARIFIER,
            NodeNames.COMPETITIVE_ANALYST: NodeNames.COMPETITIVE_ANALYST,
            NodeNames.FUNCTION_DECOMPOSER: NodeNames.FUNCTION_DECOMPOSER,
            NodeNames.TECHNICAL_EVALUATOR: NodeNames.TECHNICAL_EVALUATOR,
            NodeNames.PRD_WRITER: NodeNames.PRD_WRITER,
            NodeNames.HITL: NodeNames.HITL,
            NodeNames.EXPORT: NodeNames.EXPORT,
            END: END,
        },
    )

    # ── 功能Agent → 协调Agent（执行完回到协调Agent路由）──
    graph.add_edge(NodeNames.REQUIREMENT_CLARIFIER, NodeNames.ORCHESTRATOR)
    graph.add_edge(NodeNames.COMPETITIVE_ANALYST, NodeNames.ORCHESTRATOR)
    graph.add_edge(NodeNames.FUNCTION_DECOMPOSER, NodeNames.ORCHESTRATOR)
    graph.add_edge(NodeNames.TECHNICAL_EVALUATOR, NodeNames.ORCHESTRATOR)
    graph.add_edge(NodeNames.PRD_WRITER, NodeNames.ORCHESTRATOR)

    # ── HITL → 协调Agent（用户决策后回到协调Agent）──
    graph.add_edge(NodeNames.HITL, NodeNames.ORCHESTRATOR)

    # ── 导出 → 结束 ──
    graph.add_edge(NodeNames.EXPORT, END)

    # ── 编译图 ──
    # TODO: 后续替换为 RedisSaver 实现分布式 checkpoint
    checkpointer = MemorySaver()
    compiled_graph = graph.compile(checkpointer=checkpointer)

    return compiled_graph


# 全局图实例（单例）
graph = build_graph()
