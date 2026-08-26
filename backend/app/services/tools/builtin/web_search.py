"""
Web 搜索工具

使用 DuckDuckGo 或其他搜索 API 进行网页搜索。
Step 3: 基础实现（使用 duckduckgo-search 库）
"""
from typing import Any

from app.services.tools.base import BaseTool
from app.utils.logger import get_logger

logger = get_logger("tool.web_search")


class WebSearchTool(BaseTool):
    """Web 搜索工具"""

    name = "web_search"
    description = "搜索互联网获取最新信息，适用于竞品分析、行业趋势调研等场景"
    parameters = {
        "type": "object",
        "properties": {
            "query": {
                "type": "string",
                "description": "搜索关键词",
            },
            "max_results": {
                "type": "integer",
                "description": "最大返回结果数",
                "default": 5,
                "minimum": 1,
                "maximum": 20,
            },
        },
        "required": ["query"],
    }

    async def _run(self, query: str, max_results: int = 5, **kwargs) -> dict[str, Any]:
        """
        执行 Web 搜索

        Args:
            query: 搜索关键词
            max_results: 最大返回结果数

        Returns:
            {
                "query": str,
                "results": [
                    {
                        "title": str,
                        "url": str,
                        "snippet": str
                    }
                ],
                "total": int
            }
        """
        logger.info("web_search_start", query=query, max_results=max_results)

        try:
            # 尝试使用 duckduckgo-search
            from duckduckgo_search import DDGS

            with DDGS() as ddgs:
                results = list(ddgs.text(query, max_results=max_results))

            formatted_results = [
                {
                    "title": r.get("title", ""),
                    "url": r.get("href", ""),
                    "snippet": r.get("body", ""),
                }
                for r in results
            ]

            logger.info("web_search_complete", query=query, results_count=len(formatted_results))

            return {
                "query": query,
                "results": formatted_results,
                "total": len(formatted_results),
            }

        except ImportError:
            # duckduckgo-search 未安装，返回模拟结果
            logger.warning("duckduckgo_search_not_installed, returning mock results")
            return {
                "query": query,
                "results": [
                    {
                        "title": f"搜索结果示例 - {query}",
                        "url": "https://example.com",
                        "snippet": "这是一个搜索结果示例。安装 duckduckgo-search 库后可获取真实搜索结果。",
                    }
                ],
                "total": 1,
                "note": "模拟数据，安装 duckduckgo-search 后可获取真实结果",
            }
        except Exception as e:
            logger.error("web_search_failed", error=str(e))
            return {
                "query": query,
                "results": [],
                "total": 0,
                "error": str(e),
            }
