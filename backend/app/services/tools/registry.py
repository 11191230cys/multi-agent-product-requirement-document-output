"""
Tool Registry 工具注册中心

统一管理所有工具（内置工具 + MCP 工具），支持：
  - 工具注册/注销
  - 工具查找
  - 工具调用
  - 工具列表（供 LLM Function Calling 使用）
"""
from typing import Any, Optional

from app.services.tools.base import BaseTool
from app.utils.logger import get_logger

logger = get_logger("tool_registry")


class ToolRegistry:
    """工具注册中心"""

    def __init__(self):
        self._tools: dict[str, BaseTool] = {}

    # ═══════════════════════════════════════════
    # 注册/注销
    # ═══════════════════════════════════════════

    def register(self, tool: BaseTool) -> None:
        """注册工具"""
        if tool.name in self._tools:
            logger.warning("tool_already_registered", tool=tool.name)
        self._tools[tool.name] = tool
        logger.info("tool_registered", tool=tool.name)

    def unregister(self, tool_name: str) -> None:
        """注销工具"""
        if tool_name in self._tools:
            del self._tools[tool_name]
            logger.info("tool_unregistered", tool=tool_name)

    def register_batch(self, tools: list[BaseTool]) -> None:
        """批量注册工具"""
        for tool in tools:
            self.register(tool)

    # ═══════════════════════════════════════════
    # 查找
    # ═══════════════════════════════════════════

    def get(self, tool_name: str) -> Optional[BaseTool]:
        """获取工具"""
        return self._tools.get(tool_name)

    def has(self, tool_name: str) -> bool:
        """检查工具是否存在"""
        return tool_name in self._tools

    def list_tools(self) -> list[BaseTool]:
        """获取所有工具列表"""
        return list(self._tools.values())

    def list_tool_names(self) -> list[str]:
        """获取所有工具名称"""
        return list(self._tools.keys())

    def to_openai_format(self) -> list[dict]:
        """
        获取所有工具的 OpenAI Function Calling 格式

        Returns:
            工具定义列表，可直接传给 LLM 的 tools 参数
        """
        return [tool.to_openai_format() for tool in self._tools.values()]

    # ═══════════════════════════════════════════
    # 调用
    # ═══════════════════════════════════════════

    async def call(self, tool_name: str, **kwargs) -> dict[str, Any]:
        """
        调用工具

        Args:
            tool_name: 工具名称
            **kwargs: 工具参数

        Returns:
            {
                "success": bool,
                "result": Any,
                "error": Optional[str]
            }
        """
        tool = self.get(tool_name)
        if not tool:
            logger.error("tool_not_found", tool=tool_name)
            return {
                "success": False,
                "result": None,
                "error": f"工具 {tool_name} 不存在",
            }

        return await tool.run(**kwargs)

    async def call_function(self, function_name: str, function_arguments: str) -> dict[str, Any]:
        """
        调用工具（OpenAI Function Calling 格式）

        Args:
            function_name: 函数名（即工具名）
            function_arguments: JSON 字符串格式的参数

        Returns:
            工具执行结果
        """
        import json

        try:
            kwargs = json.loads(function_arguments) if function_arguments else {}
        except json.JSONDecodeError:
            return {
                "success": False,
                "result": None,
                "error": f"参数解析失败: {function_arguments}",
            }

        return await self.call(function_name, **kwargs)


# 全局单例
_tool_registry: Optional[ToolRegistry] = None


def get_tool_registry() -> ToolRegistry:
    """获取工具注册中心单例"""
    global _tool_registry
    if _tool_registry is None:
        _tool_registry = ToolRegistry()
        # 注册内置工具
        _register_builtin_tools(_tool_registry)
    return _tool_registry


def _register_builtin_tools(registry: ToolRegistry) -> None:
    """注册内置工具"""
    try:
        from app.services.tools.builtin.web_search import WebSearchTool
        from app.services.tools.builtin.document_reader import DocumentReaderTool

        registry.register_batch([
            WebSearchTool(),
            DocumentReaderTool(),
        ])
        logger.info("builtin_tools_registered")
    except Exception as e:
        logger.warning("builtin_tools_register_failed", error=str(e))
