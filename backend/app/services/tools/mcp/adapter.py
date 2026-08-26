"""
MCP 工具适配器

将 MCP Server 提供的工具适配为 BaseTool 接口，
使其可以统一注册到 ToolRegistry 中。
"""
from typing import Any, Optional

from app.services.tools.base import BaseTool
from app.utils.logger import get_logger

logger = get_logger("mcp_tool_adapter")


class MCPToolAdapter(BaseTool):
    """MCP 工具适配器"""

    def __init__(
        self,
        mcp_client: Any,
        tool_name: str,
        description: str,
        parameters: dict,
        server_name: str = "default",
    ):
        """
        初始化 MCP 工具适配器

        Args:
            mcp_client: MCP 客户端实例
            tool_name: 工具名称
            description: 工具描述
            parameters: 工具参数（JSON Schema）
            server_name: MCP Server 名称
        """
        self._mcp_client = mcp_client
        self.name = tool_name
        self.description = description
        self.parameters = parameters
        self.server_name = server_name
        super().__init__()

    async def _run(self, **kwargs) -> Any:
        """
        调用 MCP 工具

        Args:
            **kwargs: 工具参数

        Returns:
            工具执行结果
        """
        logger.debug(
            "mcp_tool_call",
            server=self.server_name,
            tool=self.name,
            params=kwargs,
        )

        try:
            # MCP 标准调用方式
            result = await self._mcp_client.call_tool(
                tool_name=self.name,
                arguments=kwargs,
            )

            # 解析 MCP 结果
            if hasattr(result, "content"):
                # 标准 MCP 结果格式
                texts = []
                for item in result.content:
                    if hasattr(item, "text"):
                        texts.append(item.text)
                    elif isinstance(item, dict) and "text" in item:
                        texts.append(item["text"])
                return "\n".join(texts) if texts else str(result)
            else:
                return result

        except Exception as e:
            logger.error(
                "mcp_tool_failed",
                server=self.server_name,
                tool=self.name,
                error=str(e),
            )
            raise

    def __repr__(self) -> str:
        return f"<MCPTool server={self.server_name} name={self.name}>"
