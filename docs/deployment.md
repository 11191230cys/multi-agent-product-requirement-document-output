# 部署文档

## 系统要求

- Docker >= 20.10
- Docker Compose >= 2.0
- 至少 4GB 内存（建议 8GB）
- 至少 10GB 磁盘空间
- DeepSeek API Key（必需）

## 快速部署（Docker Compose）

### 1. 克隆项目

```bash
git clone <repo-url>
cd prd-agent-system
```

### 2. 配置环境变量

```bash
cp .env.example .env
```

编辑 `.env` 文件，至少配置以下变量：

```env
# 必需：DeepSeek API Key
DEEPSEEK_API_KEY=sk-xxxxxxxxxxxxxxxxxxxxxxxx

# 可选：修改数据库密码
POSTGRES_PASSWORD=your_secure_password
NEO4J_AUTH=neo4j/your_secure_password
```

### 3. 启动所有服务

```bash
docker-compose up -d
```

首次启动会构建镜像，可能需要 5-10 分钟。

### 4. 验证服务状态

```bash
docker-compose ps
```

所有 6 个容器状态应为 `running` 或 `healthy`。

### 5. 访问应用

| 服务 | 地址 | 说明 |
|---|---|---|
| 前端 | http://localhost:3000 | 主界面 |
| 后端 API | http://localhost:8000 | API 服务 |
| API 文档 | http://localhost:8000/docs | Swagger UI |
| Neo4j Browser | http://localhost:7474 | 图谱浏览器 |
| ChromaDB | http://localhost:8001 | 向量数据库 |

### 6. 停止服务

```bash
docker-compose stop
```

### 7. 停止并移除容器（保留数据）

```bash
docker-compose down
```

### 8. 完全清理（移除数据卷，危险！）

```bash
docker-compose down -v
```

## 本地开发（不使用 Docker）

### 后端开发

```bash
cd backend

# 创建虚拟环境
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# 安装依赖
pip install poetry
poetry install

# 启动开发服务器
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### 前端开发

```bash
cd frontend

# 安装依赖
npm install

# 启动开发服务器
npm run dev
```

前端开发服务器运行在 http://localhost:3000，API 请求会代理到 http://localhost:8000。

### 本地数据库

使用 Docker 只启动数据库服务：

```bash
docker-compose up -d redis postgres neo4j chroma
```

## 配置说明

### 环境变量

| 变量 | 说明 | 默认值 |
|---|---|---|
| DEEPSEEK_API_KEY | DeepSeek API Key（必需） | - |
| DEEPSEEK_BASE_URL | API 地址 | https://api.deepseek.com/v1 |
| DEEPSEEK_MODEL | 模型名称 | deepseek-chat |
| DEEPSEEK_TEMPERATURE | 温度 | 0.7 |
| DEEPSEEK_MAX_TOKENS | 最大 token 数 | 4096 |
| POSTGRES_USER | PG 用户名 | prd_agent |
| POSTGRES_PASSWORD | PG 密码 | prd_agent_pass |
| POSTGRES_DB | PG 数据库名 | prd_agent |
| REDIS_HOST | Redis 主机 | redis |
| NEO4J_AUTH | Neo4j 认证 | neo4j/prd_agent_pass |
| CHROMA_HOST | Chroma 主机 | chroma |
| APP_ENV | 运行环境 | development |
| MCP_SERVERS | MCP Server 配置（JSON） | [] |

### MCP Server 配置

通过 `MCP_SERVERS` 环境变量配置外部 MCP 工具：

```env
MCP_SERVERS='[
  {
    "name": "filesystem",
    "transport": "stdio",
    "command": "npx",
    "args": ["-y", "@modelcontextprotocol/server-filesystem", "/data"]
  },
  {
    "name": "remote-tools",
    "transport": "sse",
    "url": "http://mcp-server:3000/sse"
  }
]'
```

## 数据持久化

所有数据通过 Docker Volume 持久化：

| Volume | 说明 |
|---|---|
| redis-data | Redis 数据（短期记忆） |
| postgres-data | PostgreSQL 数据（业务数据） |
| neo4j-data | Neo4j 数据（知识图谱） |
| chroma-data | ChromaDB 数据（向量库） |
| prd-exports | 导出的 PRD 文件 |

## 健康检查

### 后端健康检查

```bash
curl http://localhost:8000/api/v1/health
```

预期响应：
```json
{
  "status": "healthy",
  "version": "0.1.0",
  "env": "production"
}
```

### 数据库健康检查

```bash
# Redis
docker-compose exec redis redis-cli ping

# PostgreSQL
docker-compose exec postgres pg_isready -U prd_agent

# Neo4j
docker-compose exec neo4j cypher-shell -u neo4j -p prd_agent_pass "RETURN 1"
```

## 日志查看

```bash
# 查看所有服务日志
docker-compose logs -f

# 查看特定服务日志
docker-compose logs -f backend
docker-compose logs -f frontend

# 查看最近 100 行日志
docker-compose logs --tail=100 backend
```

## 常见问题

### 1. 后端启动失败，提示数据库连接错误

确保数据库服务已启动：
```bash
docker-compose up -d redis postgres neo4j chroma
docker-compose logs postgres
```

### 2. LLM 调用失败，提示 API Key 错误

检查 `.env` 文件中的 `DEEPSEEK_API_KEY` 是否正确配置，重启后端服务：
```bash
docker-compose restart backend
```

### 3. 前端无法连接后端

检查前端环境变量 `VITE_API_URL` 是否正确，确保后端服务在运行。

### 4. 端口冲突

如果默认端口被占用，修改 `docker-compose.yml` 中的端口映射：
```yaml
ports:
  - "3001:80"  # 前端改为 3001
  - "8001:8000"  # 后端改为 8001
```

### 5. 内存不足

Neo4j 和 ChromaDB 占用内存较多，如果系统内存不足，可以限制容器内存：
```yaml
deploy:
  resources:
    limits:
      memory: 1G
```

## 生产部署建议

1. **使用反向代理**：Nginx 或 Traefik 处理 HTTPS 和负载均衡
2. **数据库备份**：定期备份 PostgreSQL 和 Neo4j 数据
3. **日志收集**：使用 ELK 或 Loki 收集日志
4. **监控告警**：使用 Prometheus + Grafana 监控服务状态
5. **密钥管理**：使用 Vault 或云服务商的密钥管理服务
6. **CDN 加速**：前端静态资源使用 CDN
7. **自动扩缩容**：根据负载自动扩展后端实例
