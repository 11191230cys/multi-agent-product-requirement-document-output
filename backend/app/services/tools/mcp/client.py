"""
MCP 客户端

连接 MCP Server，发现工具，将工具注册到 ToolRegistry。

支持两种传输方式：
  1. stdio：通过标准输入输出与本地 MCP Server 通信
  2. SSE：通过 Server-Sent Events 与远程 MCP Server 通信

配置方式（环境变量）：
  MCP_SERVERS='[
    {"name": "filesystem", "transport": "stdio", "command": "npx", "args": ["-y", "@modelcontextprotocol/server-filesystem", "/path/to/dir"]},
    {"name": "remote", "transport": "sse", "url": "http://localhost:3000/sse"}
  ]'
"""
import json
import os
from typing import Any, Optional

from app.services.tools.mcp.adapter import MCPToolAdapter
from app.utils.logger import get_logger

logger = get_logger("mcp_client")


class MCPClientManager:
    """MCP 客户端管理器"""

    def __init__(self):
        self._clients: dict[str, Any] = {}
        self._servers_config: list[dict] = []
        self._connected = False

    # ═══════════════════════════════════════════
    # 配置加载
    # ═══════════════════════════════════════════

    def load_config(self) -> list[dict]:
        """
        从环境变量加载 MCP Server 配置

        Returns:
            MCP Server 配置列表
        """
        config_str = os.environ.get("MCP_SERVERS", "[]")
        try:
            self._servers_config = json.loads(config_str)
            logger.info("mcp_servers_loaded", count=len(self._servers_config))
        except json.JSONDecodeError as e:
            logger.error("mcp_servers_config_parse_failed", error=str(e))
            self._servers_config = []

        return self._servers_config

    # ═══════════════════════════════════════════
    # 连接管理
    # ═══════════════════════════════════════════

    async def connect_all(self) -> int:
        """
        连接所有配置的 MCP Server

        Returns:
            成功连接的 Server 数量
        """
        if not self._servers_config:
            self.load_config()

        connected_count = 0
        for server_config in self._servers_config:
            try:
                await self._connect_server(server_config)
                connected_count += 1
            except Exception as e:
                logger.error(
                    "mcp_server_connect_failed",
                    server=server_config.get("name", "unknown"),
                    error=str(e),
                )

        self._connected = True
        logger.info("mcp_servers_connect_complete", connected=connected_count, total=len(self._servers_config))
        return connected_count

    async def _connect_server(self, config: dict) -> None:
        """连接单个 MCP Server"""
        server_name = config.get("name", "default")
        transport = config.get("transport", "stdio")

        if transport == "stdio":
            client = await self._connect_stdio(config)
        elif transport == "sse":
            client = await self._connect_sse(config)
        else:
            raise ValueError(f"不支持的传输方式: {transport}")

        self._clients[server_name] = client
        logger.info("mcp_server_connected", name=server_name, transport=transport)

    async def _connect_stdio(self, config: dict) -> Any:
        """通过 stdio 连接 MCP Server"""
        try:
            from mcp import ClientSession
            from mcp.client.stdio import stdio_client

            command = config.get("command")
            args = config.get("args", [])

            if not command:
                raise ValueError("stdio 传输需要配置 command")

            read_stream, write_stream = stdio_client(command, args)
            session = ClientSession(read_stream, write_stream)
            await session.initialize()

            return session
        except ImportError:
            raise ImportError("MCP 库未安装，请安装 mcp 包")

    async def _connect_sse(self, config: dict) -> Any:
        """通过 SSE 连接 MCP Server"""
        try:
            from mcp import ClientSession
            from mcp.client.sse import sse_client

            url = config.get("url")
            if not url:
                raise ValueError("sse 传输需要配置 url")

            read_stream, write_stream = sse_client(url)
            session = ClientSession(read_stream, write_stream)
            await session.initialize()

            return session
        except ImportError:
            raise ImportError("MCP SSE 客户端未安装")

    # ═══════════════════════════════════════════
    # 工具发现与注册
    # ═══════════════════════════════════════════

    async def discover_tools(self, registry: Any) -> int:
        """
        发现所有 MCP Server 的工具，并注册到 ToolRegistry

        Args:
            registry: ToolRegistry 实例

        Returns:
            发现并注册的工具数量
        """
        total_tools = 0

        for server_name, client in self._clients.items():
            try:
                tools_count = await self._discover_server_tools(server_name, client, registry)
                total_tools += tools_count
            except Exception as e:
                logger.error(
                    "mcp_tools_discover_failed",
                    server=server_name,
                    error=str(e),
                )

        logger.info("mcp_tools_discover_complete", total=total_tools)
        return total_tools

    async def _discover_server_tools(
        self,
        server_name: str,
        client: Any,
        registry: Any,
    ) -> int:
        """发现单个 Server 的工具"""
        tools_result = await client.list_tools()
        tools = tools_result.tools if hasattr(tools_result, "tools") else tools_result

        count = 0
        for tool in tools:
            tool_name = tool.name if hasattr(tool, "name") else tool.get("name")
            description = tool.description if hasattr(tool, "description") else tool.get("description", "")
            parameters = tool.inputSchema if hasattr(tool, "inputSchema") else tool.get("inputSchema", {})

            # 创建适配器并注册
            adapter = MCPToolAdapter(
                mcp_client=client,
                tool_name=tool_name,
                description=description,
                parameters=parameters,
                server_name=server_name,
            )
            registry.register(adapter)
            count += 1

            logger.debug(
                "mcp_tool_registered",
                server=server_name,
                tool=tool_name,
            )

        return count

    # ═══════════════════════════════════════════
    # 关闭
    # ═══════════════════════════════════════════

    async def close_all(self) -> None:
        """关闭所有 MCP 客户端连接"""
        for server_name, client in self._clients.items():
            try:
                if hasattr(client, "close"):
                    await client.close()
                logger.info("mcp_server_closed", name=server_name)
            except Exception as e:
                logger.warning("mcp_server_close_failed", name=server_name, error=str(e))

        self._clients.clear()
        self._connected = False


# 全局单例
_mcp_manager: Optional[MCPClientManager] = None


def get_mcp_manager() -> MCPClientManager:
    """获取 MCP 客户端管理器单例"""
    global _mcp_manager
    if _mcp_manager is None:
        _mcp_manager = MCPClientManager()
    return _mcp_manager
