"""
PRD 撰写 Agent

汇总前四个阶段的产出，按照标准 PRD 模板生成结构化的 Markdown 文档。
"""
import json
from typing import Any

from app.agents.base import BaseAgent
from app.orchestration.state import PRDAgentState


class PRDWriterAgent(BaseAgent):
    """PRD 撰写 Agent"""

    name = "prd_writer"
    display_name = "PRD 撰写 Agent"
    prompt_file = "prd_writer.yaml"

    def _build_messages(self, state: PRDAgentState) -> list[dict]:
        """构建 LLM 消息"""
        requirement = state.get("requirement") or {}
        competitive = state.get("competitive_analysis") or {}
        function = state.get("function_decomposition") or {}
        technical = state.get("technical_evaluation") or {}

        # 格式化各阶段产出
        requirement_str = json.dumps(requirement, ensure_ascii=False, indent=2)
        competitive_str = json.dumps(competitive, ensure_ascii=False, indent=2)
        function_str = json.dumps(function, ensure_ascii=False, indent=2)
        technical_str = json.dumps(technical, ensure_ascii=False, indent=2)

        # 用户反馈
        feedback = self._get_user_feedback(state)
        feedback_section = ""
        if feedback:
            feedback_section = f"""
  ## 用户修改意见
  {feedback}

  请根据以上修改意见调整 PRD 文档内容。
  """

        user_content = self.user_prompt_template.format(
            requirement=requirement_str,
            competitive_analysis=competitive_str,
            function_decomposition=function_str,
            technical_evaluation=technical_str,
            feedback_section=feedback_section,
        )

        return [
            {"role": "system", "content": self.system_prompt},
            {"role": "user", "content": user_content},
        ]

    def _parse_output(self, content: str) -> dict[str, Any]:
        """解析 LLM 输出为 PRD Markdown 文档"""
        # PRD 撰写 Agent 输出的是纯 Markdown，不是 JSON
        # 去除可能的代码块包裹
        prd_content = content.strip()

        # 如果被包裹在 ```markdown ... ``` 中，提取出来
        if prd_content.startswith("```"):
            lines = prd_content.split("\n")
            # 移除第一行（```markdown）和最后一行（```）
            if lines and lines[0].startswith("```"):
                lines = lines[1:]
            if lines and lines[-1].strip() == "```":
                lines = lines[:-1]
            prd_content = "\n".join(lines).strip()

        return {"prd_draft": prd_content}


# 全局单例
_agent: PRDWriterAgent | None = None


def get_prd_writer() -> PRDWriterAgent:
    """获取 PRD 撰写 Agent 单例"""
    global _agent
    if _agent is None:
        _agent = PRDWriterAgent()
    return _agent
