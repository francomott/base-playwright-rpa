"""Telegram notification service."""

from __future__ import annotations

import logging

import requests

from config.environment_settings import EnvironmentSettings


class TelegramService:
    """Minimal Telegram client for operational notifications."""

    def __init__(self, settings: EnvironmentSettings, logger: logging.Logger) -> None:
        self.settings = settings
        self.logger = logger

    def send_message(self, message: str) -> bool:
        """Send a message when Telegram integration is enabled and configured."""
        if not self.settings.telegram_enabled:
            self.logger.debug("Telegram integration is disabled.")
            return False

        if not self.settings.telegram_bot_token or not self.settings.telegram_chat_id:
            self.logger.warning("Telegram integration is enabled but credentials are missing.")
            return False

        response = requests.post(
            url=f"https://api.telegram.org/bot{self.settings.telegram_bot_token}/sendMessage",
            json={
                "chat_id": self.settings.telegram_chat_id,
                "text": message,
            },
            timeout=15,
        )
        response.raise_for_status()
        self.logger.info("Telegram notification sent.")
        return True
