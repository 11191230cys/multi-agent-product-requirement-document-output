"""
BaseAgent 抽象类

所有功能 Agent 的基类，提供：
  - Prompt 模板加载（YAML）
  - LLM 调用封装（异步 + 重试）
  - 工具调用支持
  - 输入输出 Schema 校验
  - 结构化输出解析
"""
import json
import os
from abc import ABC, abstractmethod
from typing import Any, Optional

import yaml

from app.config import settings
from app.orchestration.state import PRDAgentState
from app.services.llm.client import get_llm
from app.utils.exceptions import AgentExecutionError, LLMError
from app.utils.logger import get_logger


class BaseAgent(ABC):
    """功能 Agent 抽象基类"""

    # 子类必须定义
    name: str = "base_agent"
    display_name: str = "基础 Agent"
    prompt_file: str = ""  # YAML 文件名（不含路径）

    def __init__(self):
        self.logger = get_logger(f"agent.{self.name}")
        self.llm = get_llm()
        self.prompt_config = self._load_prompt()
        self.max_retries = 3

    # ═══════════════════════════════════════════
    # Prompt 模板加载
    # ═══════════════════════════════════════════

    def _load_prompt(self) -> dict:
        """加载 YAML Prompt 模板"""
        if not self.prompt_file:
            return {}

        prompt_dir = os.path.join(
            os.path.dirname(os.path.dirname(__file__)),
            "agents",
            "prompts",
        )
        prompt_path = os.path.join(prompt_dir, self.prompt_file)

        if not os.path.exists(prompt_path):
            self.logger.warning("prompt_file_not_found", path=prompt_path)
            return {}

        with open(prompt_path, "r", encoding="utf-8") as f:
            config = yaml.safe_load(f)

        self.logger.debug("prompt_loaded", file=self.prompt_file)
        return config or {}

    @property
    def system_prompt(self) -> str:
        """获取系统提示词"""
        return self.prompt_config.get("system", "")

    @property
    def user_prompt_template(self) -> str:
        """获取用户提示词模板"""
        return self.prompt_config.get("user_template", "")

    @property
    def output_format(self) -> dict:
        """获取输出格式定义"""
        return self.prompt_config.get("output_format", {})

    # ═══════════════════════════════════════════
    # 核心执行方法
    # ═══════════════════════════════════════════

    async def arun(self, state: PRDAgentState) -> dict[str, Any]:
        """
        执行 Agent

        Args:
            state: 当前 LangGraph State

        Returns:
            Agent 产出 dict（会合并到 State 中）

        Raises:
            AgentExecutionError: Agent 执行失败
        """
        self.logger.info(
            "agent_start",
            agent=self.name,
            session_id=state.get("session_id"),
        )

        try:
            # 1. 构建消息
            messages = self._build_messages(state)

            # 2. 调用 LLM
            content = await self._call_llm(messages)

            # 3. 解析输出
            result = self._parse_output(content)

            # 4. 校验输出
            self._validate_output(result)

            self.logger.info(
                "agent_complete",
                agent=self.name,
                session_id=state.get("session_id"),
            )

            return result

        except LLMError as e:
            self.logger.error("agent_llm_error", agent=self.name, error=str(e))
            raise AgentExecutionError(f"{self.display_name} LLM 调用失败: {e}", self.name) from e
        except Exception as e:
            self.logger.error("agent_execution_error", agent=self.name, error=str(e))
            raise AgentExecutionError(f"{self.display_name} 执行失败: {e}", self.name) from e

    # ═══════════════════════════════════════════
    # 子类需要实现的方法
    # ═══════════════════════════════════════════

    @abstractmethod
    def _build_messages(self, state: PRDAgentState) -> list[dict]:
        """构建 LLM 消息列表"""
        ...

    @abstractmethod
    def _parse_output(self, content: str) -> dict[str, Any]:
        """解析 LLM 输出为结构化数据"""
        ...

    def _validate_output(self, result: dict[str, Any]) -> None:
        """校验输出（可选，子类可覆盖）"""
        pass

    # ═══════════════════════════════════════════
    # LLM 调用封装
    # ═══════════════════════════════════════════

    async def _call_llm(self, messages: list[dict]) -> str:
        """
        调用 LLM（带重试）

        Args:
            messages: 消息列表

        Returns:
            LLM 生成的文本内容
        """
        last_error = None
        for attempt in range(1, self.max_retries + 1):
            try:
                self.logger.debug(
                    "llm_call_attempt",
                    agent=self.name,
                    attempt=attempt,
                    messages_count=len(messages),
                )
                content = await self.llm.achat(messages)
                return content
            except Exception as e:
                last_error = e
                self.logger.warning(
                    "llm_call_retry",
                    agent=self.name,
                    attempt=attempt,
                    error=str(e),
                )
                if attempt < self.max_retries:
                    import asyncio
                    await asyncio.sleep(1 * attempt)  # 指数退避

        raise LLMError(f"LLM 调用失败（重试 {self.max_retries} 次）: {last_error}")

    async def _call_llm_structured(self, messages: list[dict]) -> dict:
        """
        调用 LLM 并返回结构化 JSON 输出

        Returns:
            解析后的 JSON dict
        """
        content = await self._call_llm(messages)
        return self._extract_json(content)

    # ═══════════════════════════════════════════
    # 工具方法
    # ═══════════════════════════════════════════

    def _extract_json(self, content: str) -> dict:
        """
        从 LLM 输出中提取 JSON

        支持：
          - 纯 JSON
          - ```json ... ``` 代码块
          - JSON 前后有其他文本
        """
        import re

        # 尝试提取 ```json ... ``` 代码块
        json_block = re.search(r"```(?:json)?\s*([\s\S]*?)\s*```", content)
        if json_block:
            try:
                return json.loads(json_block.group(1))
            except json.JSONDecodeError:
                pass

        # 尝试提取第一个 { 到最后一个 } 之间的内容
        brace_match = re.search(r"\{[\s\S]*\}", content)
        if brace_match:
            try:
                return json.loads(brace_match.group(0))
            except json.JSONDecodeError:
                pass

        # 最后尝试直接解析
        try:
            return json.loads(content)
        except json.JSONDecodeError:
            self.logger.error("json_parse_failed", content_preview=content[:500])
            raise AgentExecutionError(
                f"{self.display_name} 输出不是有效的 JSON", self.name
            )

    def _get_user_feedback(self, state: PRDAgentState) -> Optional[str]:
        """获取 HITL 用户反馈（回环时使用）"""
        return state.get("hitl_user_feedback")

    def _get_stage_output(self, state: PRDAgentState, key: str) -> Optional[dict]:
        """获取指定阶段的产出"""
        return state.get(key)
