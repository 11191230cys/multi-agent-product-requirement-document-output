"""
需求澄清 Agent

分析用户输入，识别缺失信息，输出结构化需求文档。
"""
import json
from typing import Any

from app.agents.base import BaseAgent
from app.orchestration.state import PRDAgentState, RequirementResult


class RequirementClarifierAgent(BaseAgent):
    """需求澄清 Agent"""

    name = "requirement_clarifier"
    display_name = "需求澄清 Agent"
    prompt_file = "requirement_clarifier.yaml"

    def _build_messages(self, state: PRDAgentState) -> list[dict]:
        """构建 LLM 消息"""
        user_input = state.get("user_input", "")
        messages_history = state.get("messages", [])

        # 格式化对话历史
        chat_history = ""
        for msg in messages_history[-10:]:  # 最近10条
            role = msg.get("role", "")
            content = msg.get("content", "")
            chat_history += f"{role}: {content}\n"

        # 用户反馈（HITL 回环时）
        feedback = self._get_user_feedback(state)
        feedback_section = ""
        if feedback:
            feedback_section = f"""
  ## 用户修改意见
  {feedback}

  请根据以上修改意见调整需求内容。
  """

        user_content = self.user_prompt_template.format(
            user_input=user_input,
            chat_history=chat_history or "（无历史对话）",
            feedback_section=feedback_section,
        )

        return [
            {"role": "system", "content": self.system_prompt},
            {"role": "user", "content": user_content},
        ]

    def _parse_output(self, content: str) -> dict[str, Any]:
        """解析 LLM 输出为结构化需求"""
        data = self._extract_json(content)

        # 确保所有必需字段存在
        result: RequirementResult = {
            "product_name": data.get("product_name", "未命名产品"),
            "target_users": data.get("target_users", []),
            "core_pain_points": data.get("core_pain_points", []),
            "usage_scenarios": data.get("usage_scenarios", []),
            "product_goals": data.get("product_goals", []),
            "scope_boundary": data.get("scope_boundary", {"included": [], "excluded": []}),
            "assumptions": data.get("assumptions", []),
            "raw_clarification": data.get("raw_clarification", ""),
        }

        return {"requirement": result}


# 全局单例
_agent: RequirementClarifierAgent | None = None


def get_requirement_clarifier() -> RequirementClarifierAgent:
    """获取需求澄清 Agent 单例"""
    global _agent
    if _agent is None:
        _agent = RequirementClarifierAgent()
    return _agent
