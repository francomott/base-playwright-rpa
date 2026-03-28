"""Browser session wrapper for one isolated execution."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any

from playwright.sync_api import Browser, BrowserContext, Page, Playwright


@dataclass(slots=True)
class BrowserSession:
    """Wrap Playwright resources that belong to one execution."""

    playwright: Playwright
    browser: Browser
    context: BrowserContext
    page: Page
    screenshot_directory: Path

    def screenshot(self, name: str) -> Path:
        """Capture a screenshot inside the current run directory."""
        file_path = self.screenshot_directory / f"{name}.png"
        self.page.screenshot(path=str(file_path), full_page=True)
        return file_path

    def close(self) -> None:
        """Close Playwright resources in the correct order."""
        self.context.close()
        self.browser.close()
        self.playwright.stop()

    def __enter__(self) -> "BrowserSession":
        return self

    def __exit__(self, exc_type: Any, exc: Any, traceback: Any) -> None:
        self.close()
