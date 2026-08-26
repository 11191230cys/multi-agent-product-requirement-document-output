"""
FastAPI 应用入口
"""
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.utils.logger import setup_logging

# 初始化日志
setup_logging(settings.app.log_level)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """应用生命周期：启动时初始化连接，关闭时释放"""
    from app.utils.logger import get_logger
    logger = get_logger("lifespan")

    # ── 启动 ──
    # 数据库连接失败时记录警告但不崩溃（便于本地开发调试）
    init_tasks = [
        ("postgres", _init_postgres_safe),
        ("redis", _init_redis_safe),
        ("neo4j", _init_neo4j_safe),
        ("chroma", _init_chroma_safe),
    ]
    for name, task in init_tasks:
        try:
            await task()
            logger.info(f"{name}_initialized")
        except Exception as e:
            logger.warning(f"{name}_init_failed", error=str(e))

    yield

    # ── 关闭 ──
    try:
        from app.db.postgres import close_postgres
        from app.db.redis import close_redis
        await close_postgres()
        await close_redis()
    except Exception as e:
        logger.warning("cleanup_failed", error=str(e))


async def _init_postgres_safe():
    from app.db.postgres import init_postgres
    await init_postgres()

async def _init_redis_safe():
    from app.db.redis import init_redis
    await init_redis()

async def _init_neo4j_safe():
    from app.db.neo4j import init_neo4j
    init_neo4j()

async def _init_chroma_safe():
    from app.db.chroma import init_chroma
    init_chroma()


# 创建 FastAPI 应用
app = FastAPI(
    title="PRD Agent API",
    description="多智能体产品需求文档生成系统 - 后端 API",
    version="0.1.0",
    lifespan=lifespan,
)

# CORS 中间件
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # 生产环境应限制为具体域名
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ── 健康检查 ──
@app.get("/api/v1/health", tags=["系统"])
async def health_check():
    """健康检查接口"""
    return {
        "status": "healthy",
        "version": "0.1.0",
        "env": settings.app.env,
    }


# ── API 路由注册 ──
from app.api.v1.router import api_router
app.include_router(api_router, prefix=settings.app.api_prefix)

# ── WebSocket 路由注册 ──
from app.websocket.handlers import websocket_endpoint
app.add_api_websocket_route("/ws/{session_id}", websocket_endpoint)


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host=settings.app.host,
        port=settings.app.port,
        reload=settings.app.env == "development",
    )
