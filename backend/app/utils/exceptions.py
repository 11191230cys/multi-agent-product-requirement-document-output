"""
自定义异常定义
"""


class PRDAgentError(Exception):
    """基础异常"""
    def __init__(self, message: str, code: str = "PRD_AGENT_ERROR"):
        self.message = message
        self.code = code
        super().__init__(self.message)


class LLMError(PRDAgentError):
    """LLM 调用异常"""
    def __init__(self, message: str, model: str = ""):
        super().__init__(message, code="LLM_ERROR")
        self.model = model


class AgentExecutionError(PRDAgentError):
    """Agent 执行异常"""
    def __init__(self, message: str, agent_name: str = ""):
        super().__init__(message, code="AGENT_EXECUTION_ERROR")
        self.agent_name = agent_name


class HITLTimeoutError(PRDAgentError):
    """人机回环超时异常"""
    def __init__(self, session_id: str = ""):
        super().__init__(f"HITL 超时: session={session_id}", code="HITL_TIMEOUT")
        self.session_id = session_id


class ToolExecutionError(PRDAgentError):
    """工具执行异常"""
    def __init__(self, message: str, tool_name: str = ""):
        super().__init__(message, code="TOOL_EXECUTION_ERROR")
        self.tool_name = tool_name


class MemoryError(PRDAgentError):
    """记忆层异常"""
    def __init__(self, message: str, memory_type: str = ""):
        super().__init__(message, code="MEMORY_ERROR")
        self.memory_type = memory_type
