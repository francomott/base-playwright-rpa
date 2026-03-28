"""Configuration models for environment and application settings."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


@dataclass(slots=True)
class EnvironmentSettings:
    """Represent merged settings from `.env` and JSON config."""

    environment: str
    project_name: str
    base_url: str
    log_level: str
    browser_engine: str
    headless: bool
    slow_mo_ms: int
    launch_timeout_ms: int
    default_timeout_ms: int
    viewport_width: int
    viewport_height: int
    enabled_rpas: list[str] = field(default_factory=list)
    telegram_enabled: bool = False
    telegram_bot_token: str | None = None
    telegram_chat_id: str | None = None
    login_rpa_name: str | None = None
    login_rpa_password: str | None = None
    raw_config: dict[str, Any] = field(default_factory=dict)
