"""Application configuration loaded from environment / .env."""
from __future__ import annotations

from functools import lru_cache
from pathlib import Path

from pydantic import AliasChoices, Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=Path(__file__).resolve().parent.parent / ".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    # Database
    database_url: str = "sqlite:///./fashion_intelligence.db"

    # Redis / Celery
    redis_url: str = "redis://localhost:6379/0"
    celery_broker_url: str = "redis://localhost:6379/1"
    celery_result_backend: str = "redis://localhost:6379/2"

    # OpenAI
    openai_api_key: str = ""
    openai_model: str = "gpt-4.1"

    # Collectors
    reddit_user_agent: str = "fashion-intelligence-engine/0.1"
    # Default to live collection for the free-data workflow. Collectors will
    # fall back to bundled sample signals if a source is unavailable.
    enable_live_collectors: bool = Field(
        default=True,
        validation_alias=AliasChoices("ENABLE_LIVE_COLLECTORS", "enable_live_collectors"),
    )

    # App
    log_level: str = "INFO"
    environment: str = "development"

    @property
    def ai_enabled(self) -> bool:
        return bool(self.openai_api_key.strip())


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
