"""
技术评估 Agent

基于功能拆解，评估技术可行性，定义接口边界，识别技术风险和依赖。
"""
import json
from typing import Any

from app.agents.base import BaseAgent
from app.orchestration.state import PRDAgentState, TechnicalResult


class TechnicalEvaluatorAgent(BaseAgent):
    """技术评估 Agent"""

    name = "technical_evaluator"
    display_name = "技术评估 Agent"
    prompt_file = "technical_evaluator.yaml"

    def _build_messages(self, state: PRDAgentState) -> list[dict]:
        """构建 LLM 消息"""
        requirement = state.get("requirement") or {}
        function = state.get("function_decomposition") or {}

        product_name = requirement.get("product_name", "未知产品")
        modules = json.dumps(function.get("modules", []), ensure_ascii=False)
        mvp_scope = ", ".join(function.get("mvp_scope", []))
        priority_matrix = json.dumps(function.get("priority_matrix", {}), ensure_ascii=False)

        # 用户反馈
        feedback = self._get_user_feedback(state)
        feedback_section = ""
        if feedback:
            feedback_section = f"""
  ## 用户修改意见
  {feedback}

  请根据以上修改意见调整技术评估内容。
  """

        user_content = self.user_prompt_template.format(
            product_name=product_name,
            modules=modules,
            mvp_scope=mvp_scope,
            priority_matrix=priority_matrix,
            feedback_section=feedback_section,
        )

        return [
            {"role": "system", "content": self.system_prompt},
            {"role": "user", "content": user_content},
        ]

    def _parse_output(self, content: str) -> dict[str, Any]:
        """解析 LLM 输出为结构化技术评估"""
        data = self._extract_json(content)

        result: TechnicalResult = {
            "feasibility": data.get("feasibility", {}),
            "architecture_proposal": data.get("architecture_proposal", {}),
            "api_boundaries": data.get("api_boundaries", []),
            "dependencies": data.get("dependencies", {}),
            "risks": data.get("risks", []),
            "tech_stack_suggestion": data.get("tech_stack_suggestion", []),
            "estimation": data.get("estimation", {}),
        }

        return {"technical_evaluation": result}


# 全局单例
_agent: TechnicalEvaluatorAgent | None = None


def get_technical_evaluator() -> TechnicalEvaluatorAgent:
    """获取技术评估 Agent 单例"""
    global _agent
    if _agent is None:
        _agent = TechnicalEvaluatorAgent()
    return _agent
