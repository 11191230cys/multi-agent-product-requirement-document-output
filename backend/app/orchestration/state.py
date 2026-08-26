"""
LangGraph 状态定义
PRD 多 Agent 系统的核心 State，在所有节点间传递
"""
from typing import Optional, TypedDict, Literal, Any


# ── 阶段枚举 ──
Stage = Literal[
    "init",              # 初始化
    "clarify",           # 需求澄清
    "compete",           # 竞品分析
    "decompose",         # 功能拆解
    "evaluate",          # 技术评估
    "write",             # PRD 撰写
    "hitl",              # 人机回环中
    "export",            # 导出
    "done",              # 完成
]

# ── HITL 类型枚举 ──
HITLType = Literal[
    "requirement",   # 需求确认
    "competitive",   # 竞品分析确认
    "function",      # 功能拆解确认
    "technical",     # 技术评估确认
    "final",         # 终稿确认
]


class RequirementResult(TypedDict, total=False):
    """需求澄清 Agent 产出"""
    product_name: str               # 产品名称
    target_users: list[str]         # 目标用户
    core_pain_points: list[str]     # 核心痛点
    usage_scenarios: list[str]      # 使用场景
    product_goals: list[str]        # 产品目标
    scope_boundary: dict            # 范围边界（包含/不包含）
    assumptions: list[str]          # 假设条件
    raw_clarification: str          # 原始澄清对话记录


class CompetitiveResult(TypedDict, total=False):
    """竞品分析 Agent 产出"""
    competitors: list[dict]         # 竞品列表（名称、URL、定位）
    comparison_matrix: dict         # 对比矩阵（维度 x 竞品）
    industry_trends: list[str]      # 行业趋势
    differentiation: list[str]      # 差异化机会点
    threats: list[str]               # 威胁与风险
    references: list[dict]           # 参考资料来源


class FunctionResult(TypedDict, total=False):
    """功能拆解 Agent 产出"""
    modules: list[dict]              # 功能模块（名称、描述、子功能）
    user_stories: list[dict]         # 用户故事（As a... I want... So that...）
    priority_matrix: dict            # 优先级矩阵（P0/P1/P2）
    mvp_scope: list[str]             # MVP 范围
    future_iterations: dict          # 后续迭代规划
    acceptance_criteria: dict        # 验收标准


class TechnicalResult(TypedDict, total=False):
    """技术评估 Agent 产出"""
    feasibility: dict                # 可行性分析（整体、各模块）
    architecture_proposal: dict      # 架构方案建议
    api_boundaries: list[dict]       # 接口边界定义
    dependencies: list[dict]         # 技术依赖（内部、外部、第三方）
    risks: list[dict]                # 技术风险（等级、描述、缓解措施）
    tech_stack_suggestion: list[str] # 技术栈建议
    estimation: dict                  # 工作量估算


class PRDAgentState(TypedDict):
    """
    PRD Agent 系统核心 State
    在 LangGraph 所有节点间传递，逐步填充各阶段产出
    """
    # ── 会话基本信息 ──
    session_id: str                          # 会话唯一标识
    user_id: str                             # 用户标识
    project_id: Optional[str]                # 关联项目ID
    user_input: str                          # 用户原始输入（最新一条）

    # ── 流程控制 ──
    current_stage: Stage                     # 当前阶段
    auto_mode: bool                          # 自动模式（跳过部分 HITL）
    review_loop_count: int                   # 评审回环次数
    hitl_pending: bool                       # 是否等待人工确认
    hitl_type: Optional[HITLType]            # 当前 HITL 类型
    hitl_user_feedback: Optional[str]        # 用户在 HITL 中的反馈意见

    # ── 五个功能 Agent 产出（逐步填充）──
    requirement: Optional[RequirementResult]           # 需求澄清结果
    competitive_analysis: Optional[CompetitiveResult]  # 竞品分析结果
    function_decomposition: Optional[FunctionResult]    # 功能拆解结果
    technical_evaluation: Optional[TechnicalResult]     # 技术评估结果
    prd_draft: Optional[str]                             # PRD 初稿（Markdown）
    prd_final: Optional[str]                             # PRD 终稿

    # ── 对话历史（短期记忆 → Redis）──
    messages: list[dict]                     # 完整对话历史（role, content, timestamp）

    # ── 工具调用记录 ──
    tool_calls: list[dict]                   # 工具调用历史记录

    # ── 元数据 ──
    metadata: dict[str, Any]                 # 扩展元数据
    created_at: str                          # 创建时间 ISO8601
    updated_at: str                          # 更新时间 ISO8601


def create_initial_state(
    session_id: str,
    user_id: str,
    user_input: str,
    project_id: Optional[str] = None,
    auto_mode: bool = False,
) -> PRDAgentState:
    """创建初始 State"""
    from datetime import datetime, timezone

    now = datetime.now(timezone.utc).isoformat()
    return PRDAgentState(
        session_id=session_id,
        user_id=user_id,
        project_id=project_id,
        user_input=user_input,
        current_stage="init",
        auto_mode=auto_mode,
        review_loop_count=0,
        hitl_pending=False,
        hitl_type=None,
        hitl_user_feedback=None,
        requirement=None,
        competitive_analysis=None,
        function_decomposition=None,
        technical_evaluation=None,
        prd_draft=None,
        prd_final=None,
        messages=[
            {
                "role": "user",
                "content": user_input,
                "timestamp": now,
            }
        ],
        tool_calls=[],
        metadata={},
        created_at=now,
        updated_at=now,
    )
