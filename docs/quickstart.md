# 快速启动指南

## 5 分钟快速开始

### 1. 配置 API Key

```bash
cd prd-agent-system
cp .env.example .env
```

编辑 `.env`，填入你的 DeepSeek API Key：
```env
DEEPSEEK_API_KEY=sk-你的API密钥
```

### 2. 启动服务

```bash
docker-compose up -d
```

等待所有容器启动完成（首次约 5-10 分钟）。

### 3. 开始使用

打开浏览器访问 http://localhost:3000

在输入框中输入你的产品需求，例如：
> 我想做一个 AI 驱动的个人知识管理工具，支持笔记整理、知识图谱和智能问答

点击发送，系统将自动执行以下流程：
1. 需求澄清 → 人工确认
2. 竞品分析 → 人工确认
3. 功能拆解 → 人工确认
4. 技术评估 → 人工确认
5. PRD 撰写 → 终稿确认
6. 导出 PRD 文档

### 4. 查看和导出 PRD

PRD 生成完成后，可在右侧面板查看，支持：
- 复制到剪贴板
- 导出为 Markdown 文件

---

## 核心功能说明

### 多 Agent 协作

系统包含 6 个 Agent，分工协作：

| Agent | 职责 |
|---|---|
| 协调 Agent | 状态机路由调度，不调用 LLM |
| 需求澄清 Agent | 分析需求，识别缺失信息，输出结构化需求 |
| 竞品分析 Agent | 搜索竞品，分析行业趋势，输出差异化机会 |
| 功能拆解 Agent | 拆解功能模块，编写用户故事，排定优先级 |
| 技术评估 Agent | 评估技术可行性，定义接口边界，识别风险 |
| PRD 撰写 Agent | 汇总各阶段产出，生成结构化 PRD 文档 |

### 人机回环（HITL）

每个阶段完成后，系统会暂停等待人工确认：

- **确认通过**：继续下一阶段
- **要求修改**：输入修改意见，回到对应 Agent 重新生成

支持「自动模式」：开启后跳过中间 3 个 HITL 节点，只保留需求确认和终稿确认。

### 三级记忆系统

| 记忆类型 | 存储 | 用途 |
|---|---|---|
| 短期记忆 | Redis | 会话状态、对话历史 |
| 长期记忆-关系 | PostgreSQL | 项目、会话、PRD 文档 |
| 长期记忆-图谱 | Neo4j | 需求-功能-模块关联关系 |
| 长期记忆-向量 | ChromaDB | 语义检索、RAG |

### 工具调用与 MCP

- 内置工具：Web 搜索、文档读取
- MCP 协议：支持动态接入外部工具（文件系统、数据库、API 等）

---

## API 快速参考

### 创建会话

```bash
curl -X POST http://localhost:8000/api/v1/sessions \
  -H "Content-Type: application/json" \
  -d '{"user_id": "user1", "user_input": "我想做一个AI工具"}'
```

### 执行 Agent

```bash
curl -X POST http://localhost:8000/api/v1/chat/{session_id}/run \
  -H "Content-Type: application/json" \
  -d '{"user_id": "user1", "content": "继续"}'
```

### 处理 HITL

```bash
# 确认通过
curl -X POST http://localhost:8000/api/v1/hitl/{session_id}/resolve \
  -H "Content-Type: application/json" \
  -d '{"action": "approve"}'

# 要求修改
curl -X POST http://localhost:8000/api/v1/hitl/{session_id}/resolve \
  -H "Content-Type: application/json" \
  -d '{"action": "revise", "feedback": "需求中缺少移动端支持"}'
```

### 获取 PRD

```bash
curl http://localhost:8000/api/v1/prd/{session_id}
```

### 导出 PRD

```bash
curl http://localhost:8000/api/v1/prd/{session_id}/export?format=markdown -o prd.md
```

---

## 常用命令

```bash
# 启动服务
docker-compose up -d

# 查看状态
docker-compose ps

# 查看日志
docker-compose logs -f backend

# 重启后端
docker-compose restart backend

# 停止服务
docker-compose stop

# 停止并移除容器
docker-compose down

# 进入后端容器
docker-compose exec backend bash

# 进入 PostgreSQL
docker-compose exec postgres psql -U prd_agent -d prd_agent

# 进入 Redis
docker-compose exec redis redis-cli
```

---

## 下一步

- 阅读 [架构设计文档](./architecture.md) 了解系统设计
- 阅读 [部署文档](./deployment.md) 了解生产部署
- 访问 http://localhost:8000/docs 查看完整 API 文档
