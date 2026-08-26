"""
LLM 客户端封装（DeepSeek）

DeepSeek 兼容 OpenAI API 协议，使用 openai SDK 调用。
支持：
  - 同步/异步调用
  - 流式输出
  - 重试机制（tenacity）
  - 统一的消息格式
"""
from typing import Optional, Union

from openai import AsyncOpenAI
from tenacity import retry, stop_after_attempt, wait_exponential, retry_if_exception_type

from app.config import settings
from app.utils.exceptions import LLMError
from app.utils.logger import get_logger

logger = get_logger("llm_client")


class DeepSeekClient:
    """DeepSeek LLM 客户端"""

    def __init__(self):
        self.api_key = settings.deepseek.api_key
        self.base_url = settings.deepseek.base_url
        self.model = settings.deepseek.model
        self.temperature = settings.deepseek.temperature
        self.max_tokens = settings.deepseek.max_tokens
        self.timeout = settings.deepseek.timeout

        if not self.api_key:
            logger.warning("deepseek_api_key_not_set", note="DEEPSEEK_API_KEY 未设置，LLM 调用将失败")

        # 异步客户端
        self._async_client: Optional[AsyncOpenAI] = None

    @property
    def async_client(self) -> AsyncOpenAI:
        """获取异步 OpenAI 客户端（懒加载）"""
        if self._async_client is None:
            self._async_client = AsyncOpenAI(
                api_key=self.api_key,
                base_url=self.base_url,
                timeout=self.timeout,
            )
        return self._async_client

    # ═══════════════════════════════════════════
    # 核心调用方法
    # ═══════════════════════════════════════════

    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=2, max=10),
        retry=retry_if_exception_type((Exception,)),
        reraise=True,
    )
    async def achat(
        self,
        messages: list[dict],
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None,
        **kwargs,
    ) -> str:
        """
        异步聊天补全

        Args:
            messages: 消息列表 [{"role": "system|user|assistant", "content": "..."}]
            temperature: 温度（默认使用配置值）
            max_tokens: 最大 token 数（默认使用配置值）

        Returns:
            模型生成的文本内容
        """
        try:
            response = await self.async_client.chat.completions.create(
                model=self.model,
                messages=messages,
                temperature=temperature if temperature is not None else self.temperature,
                max_tokens=max_tokens if max_tokens is not None else self.max_tokens,
                **kwargs,
            )
            content = response.choices[0].message.content or ""
            logger.debug(
                "llm_chat_success",
                model=self.model,
                tokens=response.usage.total_tokens if response.usage else None,
            )
            return content
        except Exception as e:
            logger.error("llm_chat_failed", error=str(e), model=self.model)
            raise LLMError(f"DeepSeek 调用失败: {str(e)}", model=self.model) from e

    async def astream(
        self,
        messages: list[dict],
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None,
        **kwargs,
    ):
        """
        异步流式聊天补全

        Returns:
            异步迭代器，yield 每个 chunk 的文本内容
        """
        try:
            stream = await self.async_client.chat.completions.create(
                model=self.model,
                messages=messages,
                temperature=temperature if temperature is not None else self.temperature,
                max_tokens=max_tokens if max_tokens is not None else self.max_tokens,
                stream=True,
                **kwargs,
            )
            async for chunk in stream:
                if chunk.choices and chunk.choices[0].delta.content:
                    yield chunk.choices[0].delta.content
        except Exception as e:
            logger.error("llm_stream_failed", error=str(e))
            raise LLMError(f"DeepSeek 流式调用失败: {str(e)}", model=self.model) from e

    # ═══════════════════════════════════════════
    # 便捷方法
    # ═══════════════════════════════════════════

    async def asimple_chat(
        self,
        system_prompt: str,
        user_prompt: str,
        **kwargs,
    ) -> str:
        """
        简单的系统+用户消息聊天

        Args:
            system_prompt: 系统提示词
            user_prompt: 用户提示词

        Returns:
            模型生成的文本内容
        """
        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ]
        return await self.achat(messages, **kwargs)

    async def astructured_output(
        self,
        system_prompt: str,
        user_prompt: str,
        response_format=None,
        **kwargs,
    ) -> dict:
        """
        结构化输出（JSON 模式）

        Args:
            system_prompt: 系统提示词
            user_prompt: 用户提示词
            response_format: 响应格式（如 {"type": "json_object"}）

        Returns:
            解析后的 JSON dict
        """
        import json

        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ]

        if response_format is None:
            response_format = {"type": "json_object"}

        content = await self.achat(
            messages,
            response_format=response_format,
            **kwargs,
        )

        try:
            return json.loads(content)
        except json.JSONDecodeError as e:
            logger.error("json_parse_failed", content=content[:200], error=str(e))
            raise LLMError(f"LLM 输出不是有效的 JSON: {str(e)}") from e


# 全局单例
_deepseek_client: Optional[DeepSeekClient] = None


def get_llm() -> DeepSeekClient:
    """获取 LLM 客户端单例"""
    global _deepseek_client
    if _deepseek_client is None:
        _deepseek_client = DeepSeekClient()
    return _deepseek_client
