# Makefile - PRD Agent System 常用命令

.PHONY: help up down restart logs build clean ps shell-backend shell-frontend test lint migrate

# 默认目标
help: ## 显示帮助
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | awk 'BEGIN {FS = ":.*?## "}; {printf "\033[36m%-20s\033[0m %s\n", $$1, $$2}'

# ── Docker Compose ──
up: ## 启动所有服务（后台）
	docker-compose up -d

down: ## 停止并移除所有容器
	docker-compose down

restart: ## 重启所有服务
	docker-compose restart

ps: ## 查看服务状态
	docker-compose ps

logs: ## 查看所有服务日志
	docker-compose logs -f

logs-backend: ## 查看后端日志
	docker-compose logs -f backend

logs-frontend: ## 查看前端日志
	docker-compose logs -f frontend

build: ## 重新构建镜像
	docker-compose build --no-cache

clean: ## 停止容器并移除数据卷（危险！会删除所有数据）
	docker-compose down -v

# ── 进入容器 ──
shell-backend: ## 进入后端容器
	docker-compose exec backend bash

shell-frontend: ## 进入前端容器
	docker-compose exec frontend sh

shell-redis: ## 进入 Redis CLI
	docker-compose exec redis redis-cli

shell-postgres: ## 进入 PostgreSQL
	docker-compose exec postgres psql -U prd_agent -d prd_agent

shell-neo4j: ## 进入 Neo4j Cypher Shell
	docker-compose exec neo4j cypher-shell -u neo4j -p prd_agent_pass

# ── 后端开发 ──
test: ## 运行后端测试
	docker-compose exec backend pytest tests/ -v

lint: ## 后端代码检查
	docker-compose exec backend ruff check app/

format: ## 后端代码格式化
	docker-compose exec backend ruff format app/

migrate: ## 运行数据库迁移
	docker-compose exec backend alembic upgrade head

migrate-generate: ## 生成新的迁移文件
	docker-compose exec backend alembic revision --autogenerate -m "$(msg)"

# ── 前端开发 ──
frontend-dev: ## 前端本地开发（不使用 Docker）
	cd frontend && npm run dev

frontend-build: ## 前端构建
	cd frontend && npm run build

frontend-lint: ## 前端代码检查
	cd frontend && npm run lint
