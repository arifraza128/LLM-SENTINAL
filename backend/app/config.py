"""Application configuration for LLM Sentinel.

All settings are loaded from environment variables with safe local defaults.
No secrets or external API keys are hardcoded.
"""

from functools import lru_cache
import os
from typing import List

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


def _default_database_url() -> str:
    # Vercel serverless functions have a read-only root filesystem; /tmp is writable.
    if os.getenv("VERCEL") == "1":
        return "sqlite:////tmp/llm_sentinel.db"
    return "sqlite:///./llm_sentinel.db"


class Settings(BaseSettings):
    """Centralized application settings."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        env_prefix="SENTINEL_",
        case_sensitive=False,
        extra="ignore",
    )

    # Application metadata
    app_name: str = "LLM Sentinel"
    app_version: str = "0.1.0"
    app_description: str = (
        "Automated LLM Security Assessment and Vulnerability Detection Platform"
    )
    environment: str = Field(default="development", pattern="^(development|testing|production)$")
    debug: bool = False

    # API & Server
    api_prefix: str = "/api"
    host: str = "127.0.0.1"
    port: int = Field(default=8000, ge=1, le=65535)
    cors_origins: List[str] = Field(
        default_factory=lambda: [
            "http://localhost:5173",
            "http://127.0.0.1:5173",
            "http://localhost:3000",
        ]
    )

    # Database (SQLite for MVP; /tmp on Vercel serverless; PostgreSQL via SENTINEL_DATABASE_URL)
    database_url: str = Field(default_factory=_default_database_url)

    # Security & execution guardrails
    # By default, only local demonstration targets are permitted to prevent SSRF
    # and unauthorized scanning of third-party systems.
    allow_external_targets: bool = False
    allowed_external_hosts: List[str] = Field(default_factory=list)
    request_timeout_seconds: float = Field(default=15.0, ge=1.0, le=120.0)
    max_tests_per_scan: int = Field(default=100, ge=1, le=500)

    # Logging
    log_level: str = Field(default="INFO", pattern="^(DEBUG|INFO|WARNING|ERROR|CRITICAL)$")


@lru_cache
def get_settings() -> Settings:
    """Return cached Settings instance."""
    return Settings()
