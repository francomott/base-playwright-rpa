"""Base abstraction for RPA flows."""

from __future__ import annotations

from abc import ABC, abstractmethod

from browser.browser_session import BrowserSession
from config.environment_settings import EnvironmentSettings
from core.execution_context import ExecutionContext
from services.telegram_service import TelegramService


class BaseRpa(ABC):
    """Base contract and lifecycle hooks for all automation flows."""

    rpa_name = "base_rpa"
    description = "Base RPA class."
    enabled_by_default = False

    def __init__(
        self,
        context: ExecutionContext,
        settings: EnvironmentSettings,
        browser_session: BrowserSession,
        telegram_service: TelegramService | None = None,
    ) -> None:
        self.context = context
        self.settings = settings
        self.browser_session = browser_session
        self.telegram_service = telegram_service
        self.logger = context.logger

    def run(self) -> None:
        """Execute the standard lifecycle for the flow."""
        self.logger.info("Starting RPA flow.")
        self.setup()
        try:
            self.execute()
        finally:
            self.teardown()
        self.logger.info("Finished RPA flow.")

    def setup(self) -> None:
        """Optional setup hook before the main execution."""

    @abstractmethod
    def execute(self) -> None:
        """Run the flow business logic."""

    def teardown(self) -> None:
        """Optional cleanup hook after the main execution."""
