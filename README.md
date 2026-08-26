# PRD Agent - 多智能体产品需求文档生成系统

基于 **LangGraph 状态机 + 多 Agent 协作 + 人机回环** 的工业级 PRD 文档自动生成系统。

## ✨ 核心特性

- **6 个 Agent 分工协作**：协调 Agent + 需求澄清 + 竞品分析 + 功能拆解 + 技术评估 + PRD 撰写
- **LangGraph 状态机编排**：显式状态机 + 条件边路由，支持中断/恢复
- **5 个人机回环节点**：每个阶段产出后暂停等待人工确认，支持修改回环
- **三级记忆系统**：Redis（短期）+ PostgreSQL（关系）+ Neo4j（图谱）+ ChromaDB（向量）
- **工具调用 + MCP 协议**：内置 Web 搜索/文档读取，支持动态接入外部 MCP 工具
- **DeepSeek LLM**：通过统一 LLM 接口封装，支持切换其他模型
- **React + TypeScript 前端**：对话界面 + PRD 实时预览 + 人工干预面板
- **Docker Compose 一键部署**：6 个容器，数据卷持久化

## 🏗️ 系统架构

### Agent 角色

| Agent | 职责 |
|---|---|
| 🎯 协调 Agent | 状态机路由调度、产出汇总、流程控制（纯逻辑，不调用 LLM） |
| 🔍 需求澄清 Agent | 分析用户输入、识别缺失信息、输出结构化需求 |
| 📊 竞品分析 Agent | 调用搜索工具、竞品对比、行业趋势分析 |
| 🧩 功能拆解 Agent | 模块划分、用户故事、功能优先级排序 |
| ⚙️ 技术评估 Agent | 可行性分析、接口边界、技术风险评估 |
| ✍️ PRD 撰写 Agent | 汇总前四阶段产出、按模板生成结构化 PRD |

### 状态机流程

```
INIT → 需求澄清 → HITL① → 竞品分析 → HITL② → 功能拆解 → HITL③
     → 技术评估 → HITL④ → PRD撰写 → HITL⑤ → 导出 → END
```

每个 HITL 节点支持「确认通过」和「提出修改意见（回环）」。

### 技术栈

| 层 | 技术 |
|---|---|
| 编排核心 | LangGraph (状态机 + interrupt HITL) |
| LLM | DeepSeek API |
| 短期记忆 | Redis |
| 长期记忆-关系 | PostgreSQL |
| 长期记忆-图谱 | Neo4j |
| 长期记忆-向量 | ChromaDB（本地） |
| 工具/MCP | LangChain Tools + MCP SDK |
| 后端 | FastAPI + Python 3.11 |
| 前端 | React 18 + TypeScript + Vite + TailwindCSS |
| 通信 | REST + WebSocket + SSE |
| 部署 | Docker Compose |

## 🚀 快速开始

### 前置要求

- Docker & Docker Compose
- DeepSeek API Key

### 3 步启动

```bash
# 1. 配置环境变量
cp .env.example .env
# 编辑 .env，填入 DEEPSEEK_API_KEY

# 2. 启动所有服务
docker-compose up -d

# 3. 访问应用
# 前端: http://localhost:3000
# API 文档: http://localhost:8000/docs
```

详细说明请参考 [快速启动指南](docs/quickstart.md)。

## 📁 项目结构

```
prd-agent-system/
├── docker-compose.yml              # Docker 编排（6 容器）
├── .env.example                    # 环境变量模板
├── Makefile                        # 常用命令
├── README.md
├── backend/                        # 后端（FastAPI + LangGraph）
│   ├── Dockerfile
│   ├── pyproject.toml
│   ├── alembic.ini
│   └── app/
│       ├── main.py                 # FastAPI 入口
│       ├── config.py               # 配置管理
│       ├── api/                    # API 层
│       │   ├── deps.py
│       │   └── v1/
│       │       ├── router.py
│       │       ├── sessions.py     # 会话 CRUD
│       │       ├── chat.py         # 对话/Agent执行（同步+SSE流式）
│       │       ├── hitl.py         # 人机回环
│       │       └── prd.py          # PRD文档
│       ├── orchestration/          # 编排层（LangGraph）
│       │   ├── state.py            # State 定义
│       │   ├── graph.py            # 图定义
│       │   ├── edges/router.py     # 路由逻辑
│       │   └── nodes/              # 8个节点
│       │       ├── orchestrator.py
│       │       ├── requirement_clarifier.py
│       │       ├── competitive_analyst.py
│       │       ├── function_decomposer.py
│       │       ├── technical_evaluator.py
│       │       ├── prd_writer.py
│       │       ├── hitl.py         # interrupt() 原生HITL
│       │       └── export.py
│       ├── agents/                 # Agent 层
│       │   ├── base.py             # BaseAgent 抽象类
│       │   ├── requirement_clarifier.py
│       │   ├── competitive_analyst.py
│       │   ├── function_decomposer.py
│       │   ├── technical_evaluator.py
│       │   ├── prd_writer.py
│       │   └── prompts/            # YAML Prompt 模板
│       ├── services/               # 服务层
│       │   ├── graph_runner.py     # 图执行服务（WebSocket推送）
│       │   ├── memory/             # 4个记忆服务
│       │   ├── llm/                # DeepSeek客户端+工厂
│       │   └── tools/              # Tool Registry + 内置工具 + MCP
│       ├── models/                 # 数据模型
│       │   ├── sql/                # SQLAlchemy 模型
│       │   └── schemas/            # Pydantic Schema
│       ├── db/                     # 数据库连接
│       ├── websocket/              # WebSocket 管理
│       ├── middleware/
│       └── utils/
├── frontend/                       # 前端（React + TS + Vite）
│   ├── Dockerfile
│   ├── nginx.conf
│   ├── package.json
│   └── src/
│       ├── main.tsx
│       ├── App.tsx
│       ├── api/                    # API 客户端
│       ├── components/             # 组件
│       │   ├── chat/               # 对话界面
│       │   ├── prd/                # PRD 预览
│       │   ├── hitl/               # HITL 面板
│       │   ├── common/             # 通用组件
│       │   └── layout/             # 布局
│       ├── pages/                  # 页面
│       ├── hooks/                  # 自定义 hooks
│       ├── store/                  # Zustand 状态管理
│       ├── types/                  # TypeScript 类型
│       └── styles/
└── docs/
    ├── architecture.md             # 架构设计文档
    ├── deployment.md               # 部署文档
    └── quickstart.md               # 快速启动指南
```

## 🔧 API 概览

| 端点 | 方法 | 说明 |
|---|---|---|
| `/api/v1/health` | GET | 健康检查 |
| `/api/v1/sessions` | POST | 创建会话 |
| `/api/v1/sessions` | GET | 会话列表 |
| `/api/v1/sessions/{id}` | GET | 会话状态 |
| `/api/v1/sessions/{id}` | DELETE | 删除会话 |
| `/api/v1/chat/{id}/run` | POST | 同步执行 Agent |
| `/api/v1/chat/{id}/stream` | POST | SSE 流式执行 |
| `/api/v1/hitl/{id}/status` | GET | HITL 状态 |
| `/api/v1/hitl/{id}/resolve` | POST | 提交 HITL 决策 |
| `/api/v1/prd/{id}` | GET | 获取 PRD 内容 |
| `/api/v1/prd/{id}/export` | GET | 导出 PRD |
| `/ws/{session_id}` | WS | WebSocket 实时推送 |

完整 API 文档：http://localhost:8000/docs

## 📊 服务端口

| 服务 | 端口 | 说明 |
|---|---|---|
| 前端 | 3000 | React + Nginx |
| 后端 | 8000 | FastAPI |
| Redis | 6379 | 短期记忆 |
| PostgreSQL | 5432 | 关系数据 |
| Neo4j | 7474/7687 | 知识图谱 |
| ChromaDB | 8001 | 向量数据库 |

## 📚 文档

- [架构设计文档](docs/architecture.md)
- [部署文档](docs/deployment.md)
- [快速启动指南](docs/quickstart.md)
- [API 文档](http://localhost:8000/docs)（启动后访问）

## 🤝 开发进度

- [x] Step 1: 架构设计 + 项目脚手架 + Docker 编排
- [x] Step 2: 后端核心层（LangGraph 编排 + 状态机 + 记忆层 + LLM + 数据模型 + API）
- [x] Step 3: Agent 角色完整实现 + 工具调用 + MCP 接入
- [x] Step 4: 人机回环（interrupt()）+ 多轮对话 + WebSocket 流式输出
- [x] Step 5: 前端 React+TS 界面（对话 + PRD预览 + HITL面板 + 历史）
- [x] Step 6: 联调 + 部署文档 + 快速启动指南

## 📄 License

MIT
