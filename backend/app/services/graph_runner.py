"""
GraphRunner 图执行服务

封装 LangGraph 图执行，在执行过程中通过 WebSocket 推送状态变化：
  - 阶段变化
  - Agent 开始/完成
  - Agent 产出
  - HITL 等待
  - 执行完成/错误

使用 graph.astream() 获取每个节点的流式输出。
"""
from typing import Any, Optional, AsyncGenerator

from app.orchestration.graph import graph
from app.orchestration.state import PRDAgentState
from app.services.memory.short_term import get_short_term_memory
from app.websocket.manager import get_connection_manager
from app.websocket.messages import create_message, WSMessageType
from app.utils.logger import get_logger

logger = get_logger("graph_runner")


# 节点名称 → 展示名称映射
NODE_DISPLAY_NAMES = {
    "orchestrator": "协调 Agent",
    "requirement_clarifier": "需求澄清 Agent",
    "competitive_analyst": "竞品分析 Agent",
    "function_decomposer": "功能拆解 Agent",
    "technical_evaluator": "技术评估 Agent",
    "prd_writer": "PRD 撰写 Agent",
    "hitl": "人机回环",
    "export": "导出 PRD",
}


class GraphRunner:
    """图执行服务"""

    def __init__(self):
        self.memory = get_short_term_memory()
        self.ws_manager = get_connection_manager()

    async def run(
        self,
        session_id: str,
        initial_state: Optional[PRDAgentState] = None,
        resume_data: Optional[dict] = None,
    ) -> PRDAgentState:
        """
        执行图（同步等待完成）

        Args:
            session_id: 会话 ID
            initial_state: 初始状态（首次执行时传入）
            resume_data: 恢复数据（HITL 恢复时传入，使用 Command(resume=...)）

        Returns:
            最终状态
        """
        config = {"configurable": {"thread_id": session_id}}

        try:
            if resume_data:
                # HITL 恢复执行
                from langgraph.types import Command
                result = await graph.ainvoke(
                    Command(resume=resume_data),
                    config=config,
                )
            else:
                # 首次执行
                result = await graph.ainvoke(initial_state, config=config)

            # 保存最终状态
            await self.memory.save_state(session_id, result)

            # 推送完成消息
            await self._push(session_id, WSMessageType.COMPLETE, {
                "current_stage": result.get("current_stage"),
                "hitl_pending": result.get("hitl_pending"),
                "prd_final": result.get("prd_final") is not None,
            })

            return result

        except Exception as e:
            logger.error("graph_run_failed", session_id=session_id, error=str(e))
            await self._push(session_id, WSMessageType.ERROR, {"error": str(e)})
            raise

    async def run_stream(
        self,
        session_id: str,
        initial_state: Optional[PRDAgentState] = None,
        resume_data: Optional[dict] = None,
    ) -> AsyncGenerator[dict, None]:
        """
        流式执行图，yield 每个节点的输出

        Yields:
            {
                "node": 节点名称,
                "state": 节点输出的状态更新,
            }
        """
        config = {"configurable": {"thread_id": session_id}}

        try:
            if resume_data:
                from langgraph.types import Command
                stream_input = Command(resume=resume_data)
            else:
                stream_input = initial_state

            async for event in graph.astream(stream_input, config=config, stream_mode="updates"):
                # event 是 {node_name: state_update} 格式
                for node_name, state_update in event.items():
                    display_name = NODE_DISPLAY_NAMES.get(node_name, node_name)

                    # 推送 Agent 开始/完成消息
                    if node_name != "__start__" and node_name != "__end__":
                        await self._push(session_id, WSMessageType.AGENT_COMPLETE, {
                            "node": node_name,
                            "display_name": display_name,
                            "state_update": state_update,
                        })

                        # 如果是 HITL 节点，推送等待消息
                        if node_name == "hitl" and state_update.get("hitl_pending"):
                            await self._push(session_id, WSMessageType.HITL_PENDING, {
                                "hitl_type": state_update.get("hitl_type"),
                                "display_name": NODE_DISPLAY_NAMES.get("hitl", "人机回环"),
                            })

                    yield {"node": node_name, "state": state_update}

            # 执行完成，保存状态
            final_state = await self.memory.get_state(session_id)
            if final_state:
                await self._push(session_id, WSMessageType.COMPLETE, {
                    "current_stage": final_state.get("current_stage"),
                    "hitl_pending": final_state.get("hitl_pending"),
                })

        except Exception as e:
            logger.error("graph_stream_failed", session_id=session_id, error=str(e))
            await self._push(session_id, WSMessageType.ERROR, {"error": str(e)})
            raise

    async def _push(self, session_id: str, msg_type: str, data: Any = None) -> None:
        """推送 WebSocket 消息"""
        message = create_message(msg_type, session_id, data)
        sent_count = await self.ws_manager.send_to_session(session_id, message)
        if sent_count > 0:
            logger.debug(
                "ws_message_pushed",
                session_id=session_id,
                type=msg_type,
                connections=sent_count,
            )


# 全局单例
_runner: Optional[GraphRunner] = None


def get_graph_runner() -> GraphRunner:
    """获取图执行服务单例"""
    global _runner
    if _runner is None:
        _runner = GraphRunner()
    return _runner
