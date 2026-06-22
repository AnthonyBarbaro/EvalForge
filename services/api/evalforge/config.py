from functools import lru_cache
from pathlib import Path

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    database_url: str = Field(default="sqlite:///./evalforge.sqlite3", alias="DATABASE_URL")
    redis_url: str | None = Field(default=None, alias="REDIS_URL")
    artifact_root: Path = Field(default=Path("./artifacts"), alias="ARTIFACT_ROOT")
    anthropic_api_key: str | None = Field(default=None, alias="ANTHROPIC_API_KEY")
    claude_model: str = Field(default="claude-3-5-sonnet-latest", alias="CLAUDE_MODEL")
    open_source_model: str = Field(default="local-rule-based", alias="OPEN_SOURCE_MODEL")
    enable_external_models: bool = Field(default=False, alias="ENABLE_EXTERNAL_MODELS")
    prometheus_namespace: str = Field(default="evalforge", alias="PROMETHEUS_NAMESPACE")


@lru_cache
def get_settings() -> Settings:
    settings = Settings()
    settings.artifact_root.mkdir(parents=True, exist_ok=True)
    return settings
