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
        validation_alias=AliasChoices(
            "ENABLE_LIVE_COLLECTORS", "enable_live_collectors"
        ),
    )
    # PRODUCTION SAFETY: when true, a failing live collector records the failure
    # and returns NOTHING instead of silently substituting bundled sample data.
    # This keeps stale/synthetic data from masquerading as real signals.
    strict_live: bool = Field(
        default=False,
        validation_alias=AliasChoices("STRICT_LIVE", "strict_live"),
    )

    # Reddit OAuth (script app). When set, the Reddit collector uses the
    # authenticated API (oauth.reddit.com) instead of the now-403'd public JSON.
    reddit_client_id: str = ""
    reddit_client_secret: str = ""
    reddit_username: str = ""
    reddit_password: str = ""

    # Scraping resilience
    http_timeout: float = 15.0
    http_max_retries: int = 3
    scrape_user_agents: str = (
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 "
        "(KHTML, like Gecko) Chrome/124.0 Safari/537.36|"
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
        "(KHTML, like Gecko) Chrome/123.0 Safari/537.36|"
        "Mozilla/5.0 (X11; Linux x86_64; rv:125.0) Gecko/20100101 Firefox/125.0"
    )

    # App
    log_level: str = "INFO"
    log_format: str = "text"
    environment: str = "development"
    cors_origins: str = "http://localhost:3000,http://127.0.0.1:3000"

    @property
    def ai_enabled(self) -> bool:
        return bool(self.openai_api_key.strip())

    @property
    def reddit_oauth_ready(self) -> bool:
        return bool(self.reddit_client_id.strip() and self.reddit_client_secret.strip())

    @property
    def user_agent_list(self) -> list[str]:
        return [ua.strip() for ua in self.scrape_user_agents.split("|") if ua.strip()]

    @property
    def cors_origin_list(self) -> list[str]:
        return [
            origin.strip() for origin in self.cors_origins.split(",") if origin.strip()
        ]


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
