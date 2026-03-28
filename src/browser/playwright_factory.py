"""Playwright factory for isolated browser sessions."""

from __future__ import annotations

from playwright.sync_api import sync_playwright

from browser.browser_session import BrowserSession
from config.environment_settings import EnvironmentSettings
from core.execution_context import ExecutionContext


class PlaywrightFactory:
    """Create Playwright browser resources with project conventions."""

    def __init__(self, settings: EnvironmentSettings) -> None:
        self.settings = settings

    def build_session(self, context: ExecutionContext) -> BrowserSession:
        """Create a fresh browser, context, and page for one execution."""
        playwright = sync_playwright().start()
        browser_type = getattr(playwright, self.settings.browser_engine)
        browser = browser_type.launch(
            headless=self.settings.headless,
            slow_mo=self.settings.slow_mo_ms,
            timeout=self.settings.launch_timeout_ms,
        )
        browser_context = browser.new_context(
            viewport={
                "width": self.settings.viewport_width,
                "height": self.settings.viewport_height,
            }
        )
        browser_context.set_default_timeout(self.settings.default_timeout_ms)
        page = browser_context.new_page()
        return BrowserSession(
            playwright=playwright,
            browser=browser,
            context=browser_context,
            page=page,
            screenshot_directory=context.screenshot_directory,
        )
