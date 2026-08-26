"""
应用配置管理
使用 pydantic-settings 从环境变量加载配置
"""
from functools import lru_cache
from typing import Optional

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class DeepSeekSettings(BaseSettings):
    """DeepSeek LLM 配置"""
    model_config = SettingsConfigDict(env_prefix="DEEPSEEK_", extra="ignore")

    api_key: str = Field(default="", description="DeepSeek API Key")
    base_url: str = Field(default="https://api.deepseek.com/v1", description="API Base URL")
    model: str = Field(default="deepseek-chat", description="模型名称")
    temperature: float = Field(default=0.7, ge=0.0, le=2.0)
    max_tokens: int = Field(default=4096, ge=1)
    timeout: int = Field(default=60, description="请求超时（秒）")


class PostgresSettings(BaseSettings):
    """PostgreSQL 配置"""
    model_config = SettingsConfigDict(env_prefix="POSTGRES_", extra="ignore")

    user: str = "prd_agent"
    password: str = "prd_agent_pass"
    db: str = "prd_agent"
    host: str = "postgres"
    port: int = 5432

    @property
    def async_url(self) -> str:
        return f"postgresql+asyncpg://{self.user}:{self.password}@{self.host}:{self.port}/{self.db}"

    @property
    def sync_url(self) -> str:
        return f"postgresql://{self.user}:{self.password}@{self.host}:{self.port}/{self.db}"


class RedisSettings(BaseSettings):
    """Redis 配置"""
    model_config = SettingsConfigDict(env_prefix="REDIS_", extra="ignore")

    host: str = "redis"
    port: int = 6379
    db: int = 0
    password: Optional[str] = None

    @property
    def url(self) -> str:
        auth = f":{self.password}@" if self.password else ""
        return f"redis://{auth}{self.host}:{self.port}/{self.db}"


class Neo4jSettings(BaseSettings):
    """Neo4j 配置"""
    model_config = SettingsConfigDict(env_prefix="NEO4J_", extra="ignore")

    uri: str = "bolt://neo4j:7687"
    user: str = "neo4j"
    password: str = "prd_agent_pass"


class ChromaSettings(BaseSettings):
    """ChromaDB 配置"""
    model_config = SettingsConfigDict(env_prefix="CHROMA_", extra="ignore")

    host: str = "chroma"
    port: int = 8000
    collection_prefix: str = "prd_agent"

    @property
    def url(self) -> str:
        return f"http://{self.host}:{self.port}"


class AppSettings(BaseSettings):
    """应用全局配置"""
    model_config = SettingsConfigDict(env_prefix="APP_", extra="ignore")

    env: str = Field(default="development", description="运行环境")
    host: str = "0.0.0.0"
    port: int = 8000
    log_level: str = "INFO"
    api_prefix: str = "/api/v1"

    # HITL 配置
    hitl_timeout: int = Field(default=86400, description="人机回环超时时间（秒），默认24小时")
    auto_mode_default: bool = Field(default=False, description="是否默认开启自动模式（跳过部分HITL）")

    # 评审回环最大次数
    max_review_loops: int = Field(default=3, ge=1, le=10)


class Settings(BaseSettings):
    """总配置聚合"""
    model_config = SettingsConfigDict(extra="ignore")

    app: AppSettings = Field(default_factory=AppSettings)
    deepseek: DeepSeekSettings = Field(default_factory=DeepSeekSettings)
    postgres: PostgresSettings = Field(default_factory=PostgresSettings)
    redis: RedisSettings = Field(default_factory=RedisSettings)
    neo4j: Neo4jSettings = Field(default_factory=Neo4jSettings)
    chroma: ChromaSettings = Field(default_factory=ChromaSettings)


@lru_cache
def get_settings() -> Settings:
    """获取单例配置（带缓存）"""
    return Settings()


settings = get_settings()
