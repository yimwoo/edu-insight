from pathlib import Path

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    app_name: str = Field(default="EduInsight-AI", alias="APP_NAME")
    app_env: str = Field(default="dev", alias="APP_ENV")
    log_level: str = Field(default="INFO", alias="LOG_LEVEL")

    api_host: str = Field(default="127.0.0.1", alias="API_HOST")
    api_port: int = Field(default=8000, alias="API_PORT")

    database_url: str = Field(
        default="postgresql+psycopg://eduinsight:eduinsight@localhost:5432/eduinsight",
        alias="DATABASE_URL",
    )

    redis_url: str = Field(default="redis://localhost:6379/0", alias="REDIS_URL")
    celery_broker_url: str = Field(default="redis://localhost:6379/0", alias="CELERY_BROKER_URL")
    celery_result_backend: str = Field(
        default="redis://localhost:6379/1",
        alias="CELERY_RESULT_BACKEND",
    )
    celery_task_always_eager: bool = Field(default=True, alias="CELERY_TASK_ALWAYS_EAGER")

    opensearch_url: str = Field(default="http://localhost:9200", alias="OPENSEARCH_URL")
    opensearch_index: str = Field(default="eduinsight_chunks_v1", alias="OPENSEARCH_INDEX")

    artifact_root: Path = Field(default=Path("data"), alias="ARTIFACT_ROOT")
    default_language: str = Field(default="zh", alias="DEFAULT_LANGUAGE")
    default_chunk_size: int = Field(default=900, alias="DEFAULT_CHUNK_SIZE")
    default_chunk_overlap: int = Field(default=120, alias="DEFAULT_CHUNK_OVERLAP")


def get_settings() -> Settings:
    return Settings()


def ensure_artifact_root(settings: Settings | None = None) -> Path:
    runtime_settings = settings or get_settings()
    runtime_settings.artifact_root.mkdir(parents=True, exist_ok=True)
    return runtime_settings.artifact_root
