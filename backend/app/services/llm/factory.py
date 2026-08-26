"""
LLM 工厂

支持多种 LLM 后端的统一工厂模式。
当前支持：
  - deepseek（默认）

未来可扩展：
  - openai
  - anthropic
  - 本地模型（Ollama / vLLM）
"""
from typing import Optional

from app.config import settings
from app.services.llm.client import DeepSeekClient, get_llm
from app.utils.logger import get_logger

logger = get_logger("llm_factory")


# 支持的 LLM 提供商
SUPPORTED_PROVIDERS = {
    "deepseek": DeepSeekClient,
}


class LLMFactory:
    """LLM 工厂类"""

    def __init__(self):
        self._clients: dict[str, object] = {}

    def get_client(self, provider: Optional[str] = None):
        """
        获取 LLM 客户端

        Args:
            provider: LLM 提供商名称（默认使用配置中的 deepseek）

        Returns:
            LLM 客户端实例
        """
        provider = provider or "deepseek"

        if provider not in SUPPORTED_PROVIDERS:
            raise ValueError(
                f"不支持的 LLM 提供商: {provider}，支持的提供商: {list(SUPPORTED_PROVIDERS.keys())}"
            )

        if provider not in self._clients:
            client_class = SUPPORTED_PROVIDERS[provider]
            self._clients[provider] = client_class()
            logger.info("llm_client_created", provider=provider)

        return self._clients[provider]

    def get_default(self):
        """获取默认 LLM 客户端（deepseek）"""
        return self.get_client("deepseek")


# 全局单例
_llm_factory: Optional[LLMFactory] = None


def get_llm_factory() -> LLMFactory:
    """获取 LLM 工厂单例"""
    global _llm_factory
    if _llm_factory is None:
        _llm_factory = LLMFactory()
    return _llm_factory
