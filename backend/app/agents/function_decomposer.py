"""
功能拆解 Agent

基于产品需求和竞品分析，拆解功能模块，编写用户故事，排定优先级。
"""
import json
from typing import Any

from app.agents.base import BaseAgent
from app.orchestration.state import PRDAgentState, FunctionResult


class FunctionDecomposerAgent(BaseAgent):
    """功能拆解 Agent"""

    name = "function_decomposer"
    display_name = "功能拆解 Agent"
    prompt_file = "function_decomposer.yaml"

    def _build_messages(self, state: PRDAgentState) -> list[dict]:
        """构建 LLM 消息"""
        requirement = state.get("requirement") or {}
        competitive = state.get("competitive_analysis") or {}

        product_name = requirement.get("product_name", "未知产品")
        target_users = ", ".join(requirement.get("target_users", []))
        core_pain_points = ", ".join(requirement.get("core_pain_points", []))
        product_goals = ", ".join(requirement.get("product_goals", []))
        scope_boundary = json.dumps(requirement.get("scope_boundary", {}), ensure_ascii=False)

        differentiation = ", ".join(competitive.get("differentiation", []))
        industry_trends = ", ".join(competitive.get("industry_trends", []))

        # 用户反馈
        feedback = self._get_user_feedback(state)
        feedback_section = ""
        if feedback:
            feedback_section = f"""
  ## 用户修改意见
  {feedback}

  请根据以上修改意见调整功能拆解内容。
  """

        user_content = self.user_prompt_template.format(
            product_name=product_name,
            target_users=target_users,
            core_pain_points=core_pain_points,
            product_goals=product_goals,
            scope_boundary=scope_boundary,
            differentiation=differentiation,
            industry_trends=industry_trends,
            feedback_section=feedback_section,
        )

        return [
            {"role": "system", "content": self.system_prompt},
            {"role": "user", "content": user_content},
        ]

    def _parse_output(self, content: str) -> dict[str, Any]:
        """解析 LLM 输出为结构化功能拆解"""
        data = self._extract_json(content)

        result: FunctionResult = {
            "modules": data.get("modules", []),
            "user_stories": data.get("user_stories", []),
            "priority_matrix": data.get("priority_matrix", {"P0": [], "P1": [], "P2": []}),
            "mvp_scope": data.get("mvp_scope", []),
            "future_iterations": data.get("future_iterations", {}),
            "acceptance_criteria": data.get("acceptance_criteria", {}),
        }

        return {"function_decomposition": result}


# 全局单例
_agent: FunctionDecomposerAgent | None = None


def get_function_decomposer() -> FunctionDecomposerAgent:
    """获取功能拆解 Agent 单例"""
    global _agent
    if _agent is None:
        _agent = FunctionDecomposerAgent()
    return _agent
