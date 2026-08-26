"""
竞品分析 Agent

基于产品需求，分析竞品和行业趋势，输出结构化竞品分析报告。
支持调用 Web 搜索工具获取实时信息。
"""
from typing import Any

from app.agents.base import BaseAgent
from app.orchestration.state import PRDAgentState, CompetitiveResult


class CompetitiveAnalystAgent(BaseAgent):
    """竞品分析 Agent"""

    name = "competitive_analyst"
    display_name = "竞品分析 Agent"
    prompt_file = "competitive_analyst.yaml"

    def _build_messages(self, state: PRDAgentState) -> list[dict]:
        """构建 LLM 消息"""
        requirement = state.get("requirement") or {}

        product_name = requirement.get("product_name", "未知产品")
        target_users = ", ".join(requirement.get("target_users", []))
        core_pain_points = ", ".join(requirement.get("core_pain_points", []))
        product_goals = ", ".join(requirement.get("product_goals", []))

        # 用户反馈
        feedback = self._get_user_feedback(state)
        feedback_section = ""
        if feedback:
            feedback_section = f"""
  ## 用户修改意见
  {feedback}

  请根据以上修改意见调整竞品分析内容。
  """

        user_content = self.user_prompt_template.format(
            product_name=product_name,
            target_users=target_users,
            core_pain_points=core_pain_points,
            product_goals=product_goals,
            feedback_section=feedback_section,
        )

        return [
            {"role": "system", "content": self.system_prompt},
            {"role": "user", "content": user_content},
        ]

    def _parse_output(self, content: str) -> dict[str, Any]:
        """解析 LLM 输出为结构化竞品分析"""
        data = self._extract_json(content)

        result: CompetitiveResult = {
            "competitors": data.get("competitors", []),
            "comparison_matrix": data.get("comparison_matrix", {}),
            "industry_trends": data.get("industry_trends", []),
            "differentiation": data.get("differentiation", []),
            "threats": data.get("threats", []),
            "references": data.get("references", []),
        }

        return {"competitive_analysis": result}


# 全局单例
_agent: CompetitiveAnalystAgent | None = None


def get_competitive_analyst() -> CompetitiveAnalystAgent:
    """获取竞品分析 Agent 单例"""
    global _agent
    if _agent is None:
        _agent = CompetitiveAnalystAgent()
    return _agent
