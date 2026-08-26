"""
BaseTool 抽象类

所有工具（内置工具、MCP 工具）的基类。
"""
from abc import ABC, abstractmethod
from typing import Any, Optional


class BaseTool(ABC):
    """工具抽象基类"""

    # 子类必须定义
    name: str = "base_tool"
    description: str = "基础工具"
    parameters: dict = {}  # JSON Schema 格式的参数定义

    def __init__(self):
        pass

    @abstractmethod
    async def _run(self, **kwargs) -> Any:
        """
        执行工具（子类实现）

        Args:
            **kwargs: 工具参数

        Returns:
            工具执行结果
        """
        ...

    async def run(self, **kwargs) -> dict[str, Any]:
        """
        执行工具（带错误处理）

        Returns:
            {
                "success": bool,
                "result": Any,
                "error": Optional[str]
            }
        """
        from app.utils.logger import get_logger
        logger = get_logger(f"tool.{self.name}")

        try:
            logger.debug("tool_run_start", tool=self.name, params=kwargs)
            result = await self._run(**kwargs)
            logger.debug("tool_run_complete", tool=self.name)
            return {
                "success": True,
                "result": result,
                "error": None,
            }
        except Exception as e:
            logger.error("tool_run_failed", tool=self.name, error=str(e))
            return {
                "success": False,
                "result": None,
                "error": str(e),
            }

    def to_openai_format(self) -> dict:
        """
        转换为 OpenAI Function Calling 格式

        Returns:
            {
                "type": "function",
                "function": {
                    "name": str,
                    "description": str,
                    "parameters": dict
                }
            }
        """
        return {
            "type": "function",
            "function": {
                "name": self.name,
                "description": self.description,
                "parameters": self.parameters,
            },
        }

    def __repr__(self) -> str:
        return f"<Tool name={self.name}>"
