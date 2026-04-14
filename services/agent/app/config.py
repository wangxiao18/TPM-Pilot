"""Shared configuration for all services"""
from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):
    # Application
    app_name: str = "TPM-Pilot"
    app_version: str = "1.0.0"
    app_env: str = "production"
    secret_key: str = "change-me"
    jwt_secret: str = "change-me"
    jwt_algorithm: str = "HS256"
    jwt_expire_minutes: int = 480  # 8 hours

    # Database
    database_url: str = "postgresql+asyncpg://tpm:tpm123@localhost:5432/tpm_pilot"
    database_pool_size: int = 20
    database_max_overflow: int = 10

    # Redis
    redis_url: str = "redis://localhost:6379/0"

    # Vector DB
    milvus_host: str = "localhost"
    milvus_port: int = 19530

    # MinIO
    minio_endpoint: str = "localhost:9000"
    minio_access_key: str = "minioadmin"
    minio_secret_key: str = "minioadmin123"
    minio_bucket: str = "tpm-pilot"
    minio_secure: bool = False

    # LLM
    llm_provider: str = "qwen"
    llm_api_key: str = ""
    llm_api_base: str = "https://dashscope.aliyuncs.com/compatible-mode/v1"
    llm_model: str = "qwen-plus"
    llm_max_tokens: int = 4096
    llm_temperature: float = 0.7

    # Internal service URLs
    knowledge_service_url: str = "http://localhost:8003"
    scheduler_service_url: str = "http://localhost:8001"

    # CORS
    cors_origins: list[str] = ["http://localhost:3000", "http://localhost:5173"]

    # Logging
    log_level: str = "INFO"
    log_format: str = "text"

    # Plugin
    plugin_dir: str = "/app/plugins"

    # Notification
    notification_provider: str = "none"

    model_config = {"env_file": ".env", "env_file_encoding": "utf-8", "extra": "ignore"}


@lru_cache
def get_settings() -> Settings:
    return Settings()
