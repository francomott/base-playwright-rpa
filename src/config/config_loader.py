"""Load and validate project configuration."""

from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Any

from dotenv import load_dotenv

from config.environment_settings import EnvironmentSettings
from core.project_paths import ProjectPaths


class ConfigLoader:
    """Load `.env`, environment-specific JSON, and produce typed settings."""

    def __init__(self, project_paths: ProjectPaths) -> None:
        self.project_paths = project_paths

    def load(self, environment: str | None = None) -> EnvironmentSettings:
        """Load the merged project configuration."""
        env_file = self.project_paths.root / ".env"
        if env_file.exists():
            load_dotenv(env_file)

        resolved_environment = (environment or os.getenv("APP_ENV") or "local").strip().lower()
        config_path = self.project_paths.configs / f"config_{resolved_environment}.json"
        if not config_path.exists():
            raise FileNotFoundError(f"Configuration file not found: {config_path}")

        config_data = self._load_json(config_path)
        self._validate(config_data, config_path)
        browser = config_data["browser"]
        viewport = browser["viewport"]
        execution = config_data.get("execution", {})
        integrations = config_data.get("integrations", {})

        return EnvironmentSettings(
            environment=resolved_environment,
            project_name=config_data["project_name"],
            base_url=config_data["base_url"],
            log_level=(os.getenv("LOG_LEVEL") or "INFO").upper(),
            browser_engine=browser["engine"],
            headless=bool(browser["headless"]),
            slow_mo_ms=int(browser.get("slow_mo_ms", 0)),
            launch_timeout_ms=int(browser.get("launch_timeout_ms", 30000)),
            default_timeout_ms=int(browser.get("default_timeout_ms", 30000)),
            viewport_width=int(viewport["width"]),
            viewport_height=int(viewport["height"]),
            enabled_rpas=list(execution.get("enabled_rpas", [])),
            telegram_enabled=bool(integrations.get("telegram_enabled", False)),
            telegram_bot_token=os.getenv("TELEGRAM_BOT_TOKEN"),
            telegram_chat_id=os.getenv("TELEGRAM_CHAT_ID"),
            login_rpa_name=os.getenv("LOGIN_RPA_NAME"),
            login_rpa_password=os.getenv("LOGIN_RPA_PASSWORD"),
            raw_config=config_data,
        )

    @staticmethod
    def _load_json(config_path: Path) -> dict[str, Any]:
        """Read a JSON configuration file."""
        with config_path.open("r", encoding="utf-8") as file:
            return json.load(file)

    @staticmethod
    def _validate(config_data: dict[str, Any], config_path: Path) -> None:
        """Validate the minimum required config structure."""
        required_top_level_keys = ("project_name", "base_url", "browser")
        missing = [key for key in required_top_level_keys if key not in config_data]
        if missing:
            joined = ", ".join(missing)
            raise ValueError(f"Missing required keys in {config_path.name}: {joined}")

        browser = config_data["browser"]
        required_browser_keys = ("engine", "headless", "viewport")
        missing_browser = [key for key in required_browser_keys if key not in browser]
        if missing_browser:
            joined = ", ".join(missing_browser)
            raise ValueError(f"Missing browser keys in {config_path.name}: {joined}")

        viewport = browser["viewport"]
        if "width" not in viewport or "height" not in viewport:
            raise ValueError(f"Browser viewport must define width and height in {config_path.name}.")
