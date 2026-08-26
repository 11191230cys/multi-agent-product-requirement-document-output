# 架构设计文档

## 1. 系统总览

PRD Agent 是一个基于 LangGraph 状态机的多 Agent 协作系统，通过 6 个 Agent 的分工协作，自动生成结构化的产品需求文档（PRD）。

### 1.1 设计原则

- **状态机驱动**：所有流程通过 LangGraph 显式状态机控制，避免隐式状态混乱
- **人机回环**：每个关键阶段产出后暂停，等待人工确认，确保质量
- **记忆分层**：短期记忆（Redis）+ 长期记忆（PG/Neo4j/Chroma）三级存储
- **工具可扩展**：统一 Tool Registry，支持内置工具和 MCP 协议外部工具
- **工业级分层**：API → 编排 → Agent → 服务 → 基础设施，五层架构

## 2. 分层架构

```
┌─────────────────────────────────────────────────────┐
│  API Layer (FastAPI)                                  │
│  REST 接口 · WebSocket 流式推送 · 依赖注入            │
├─────────────────────────────────────────────────────┤
│  Orchestration Layer (LangGraph)                      │
│  状态机定义 · 节点注册 · 条件边路由 · Checkpoint       │
├─────────────────────────────────────────────────────┤
│  Agent Layer                                           │
│  6 个 Agent · Prompt 管理 · 输入输出 Schema            │
├─────────────────────────────────────────────────────┤
│  Service Layer                                         │
│  记忆服务 · LLM 服务 · 工具服务 · MCP 客户端 · PRD导出 │
├─────────────────────────────────────────────────────┤
│  Infrastructure Layer                                  │
│  Redis · PostgreSQL · Neo4j · ChromaDB · DeepSeek API │
└─────────────────────────────────────────────────────┘
```

### 2.1 各层职责

| 层 | 职责 | 关键模块 |
|---|---|---|
| API Layer | 接收请求、参数校验、流式响应、WebSocket 推送 | `app/api/` |
| Orchestration Layer | LangGraph 状态机定义、节点调度、条件路由、Checkpoint 持久化 | `app/orchestration/` |
| Agent Layer | 各 Agent 业务逻辑、Prompt 模板、输入输出结构化 | `app/agents/` |
| Service Layer | 记忆读写、LLM 调用封装、工具注册执行、MCP 通信、PRD 导出 | `app/services/` |
| Infrastructure Layer | 数据库连接池、外部 API 客户端 | `app/db/` |

## 3. Agent 角色设计

### 3.1 协调 Agent (Orchestrator)

- **职责**：唯一路由中枢，根据 State 中的阶段和产出状态，决定下一个执行节点
- **输入**：完整 State
- **输出**：路由决策（下一个节点名称）
- **不调用 LLM**：纯逻辑路由（基于规则），避免额外 LLM 调用开销

### 3.2 需求澄清 Agent

- **职责**：分析用户输入，识别缺失信息，主动提问补全，输出结构化需求
- **工具**：可调用历史需求检索（ChromaDB RAG）
- **产出**：`RequirementResult`（产品名称、目标用户、核心痛点、使用场景、产品目标、范围边界）

### 3.3 竞品分析 Agent

- **职责**：基于需求调用搜索工具，分析竞品，输出对比矩阵和差异化机会
- **工具**：Web 搜索、竞品知识库检索
- **产出**：`CompetitiveResult`（竞品列表、对比矩阵、行业趋势、差异化、威胁）

### 3.4 功能拆解 Agent

- **职责**：基于需求和竞品分析，拆解功能模块，编写用户故事，排定优先级
- **工具**：历史功能拆解检索
- **产出**：`FunctionResult`（模块、用户故事、优先级矩阵、MVP 范围、验收标准）

### 3.5 技术评估 Agent

- **职责**：评估功能实现的技术可行性，定义接口边界，识别风险和依赖
- **工具**：技术文档检索、代码库检索（可选）
- **产出**：`TechnicalResult`（可行性、架构建议、接口边界、依赖、风险、技术栈建议、估算）

### 3.6 PRD 撰写 Agent

- **职责**：汇总前四个 Agent 的产出，按 PRD 模板生成结构化文档
- **工具**：PRD 模板检索、历史 PRD 参考
- **产出**：`prd_draft`（Markdown 格式 PRD 初稿）

## 4. 状态机设计

### 4.1 状态流转图

详见 `README.md` 中的状态机流程。

### 4.2 状态数据结构

详见 `backend/app/orchestration/state.py` 中的 `PRDAgentState` 定义。

### 4.3 条件边路由逻辑

协调 Agent 的路由决策基于以下规则：

```
if requirement is None: → 需求澄清
elif hitl_pending and hitl_type == "requirement": → HITL①
elif competitive_analysis is None: → 竞品分析
elif hitl_pending and hitl_type == "competitive": → HITL②
elif function_decomposition is None: → 功能拆解
elif hitl_pending and hitl_type == "function": → HITL③
elif technical_evaluation is None: → 技术评估
elif hitl_pending and hitl_type == "technical": → HITL④
elif prd_draft is None: → PRD撰写
elif hitl_pending and hitl_type == "final": → HITL⑤
else: → 导出
```

### 4.4 人机回环机制

- 使用 LangGraph `interrupt()` 原生支持
- 中断时完整 State 持久化到 Redis（Checkpoint）
- 用户通过 API `/api/v1/hitl/{session_id}/resolve` 恢复执行
- 支持「确认通过」和「提出修改意见」两种操作
- 自动模式下跳过 HITL②③④，只保留 ①⑤

## 5. 记忆架构

### 5.1 短期记忆（Redis）

| 数据 | Key 模式 | TTL |
|---|---|---|
| 会话状态 | `prd:session:{id}:state` | 24h |
| 对话历史 | `prd:session:{id}:messages` (List) | 24h |
| LangGraph Checkpoint | `prd:graph:{id}:checkpoint` | 24h |
| HITL 等待状态 | `prd:hitl:{id}:pending` | 24h |

### 5.2 长期记忆-关系型（PostgreSQL）

| 表 | 内容 |
|---|---|
| `users` | 用户信息 |
| `projects` | 项目信息 |
| `sessions` | 会话记录（关联用户、项目） |
| `prd_documents` | PRD 文档（版本、状态、内容） |
| `agent_outputs` | 各 Agent 产出快照 |

### 5.3 长期记忆-图谱（Neo4j）

| 节点类型 | 关系类型 |
|---|---|
| `Requirement` | `HAS_FUNCTION` → Function |
| `Function` | `DEPENDS_ON` → Function |
| `Module` | `CONTAINS` → Function |
| `PRD` | `INCLUDES` → Requirement |

### 5.4 长期记忆-向量（ChromaDB）

| 集合 | 内容 | 用途 |
|---|---|---|
| `requirements` | 历史需求文档 | 需求澄清 RAG |
| `competitors` | 竞品分析资料 | 竞品分析 RAG |
| `prd_templates` | PRD 模板 | PRD 撰写参考 |
| `historical_prd` | 历史 PRD 全文 | 相似案例检索 |

## 6. 工具与 MCP

### 6.1 工具注册中心

所有工具统一注册到 `ToolRegistry`，支持：
- 内置工具（Web 搜索、文档读取、代码检索等）
- MCP 工具（通过 MCP 协议动态发现和调用外部工具）

### 6.2 MCP 集成

- 使用官方 `mcp` Python SDK
- 支持 stdio 和 SSE 两种传输方式
- MCP 工具在启动时动态发现，注册到 ToolRegistry
- Agent 调用时通过统一接口透明调用

## 7. 部署架构

### 7.1 Docker Compose 服务

| 容器 | 镜像 | 端口 |
|---|---|---|
| frontend | nginx:alpine (构建自 node:20) | 3000 |
| backend | python:3.11-slim | 8000 |
| redis | redis:7-alpine | 6379 |
| postgres | postgres:16-alpine | 5432 |
| neo4j | neo4j:5-community | 7474/7687 |
| chroma | chromadb/chroma | 8001 |

### 7.2 网络

所有容器通过 `prd-network` bridge 网络互联，服务间通过容器名 DNS 解析。

### 7.3 数据持久化

所有数据库使用 Docker Volume 持久化，容器重建不丢失数据。

## 8. 扩展性设计

### 8.1 新增 Agent

1. 在 `app/orchestration/nodes/` 创建节点文件
2. 在 `app/agents/` 创建 Agent 逻辑和 Prompt
3. 在 `state.py` 添加产出字段
4. 在 `graph.py` 注册节点和边
5. 在协调 Agent 路由逻辑中添加分支

### 8.2 新增工具

1. 内置工具：在 `app/services/tools/builtin/` 创建，注册到 ToolRegistry
2. MCP 工具：配置 MCP Server 地址，启动时自动发现

### 8.3 切换 LLM

在 `app/services/llm/factory.py` 中添加新 LLM 客户端，通过配置切换。
