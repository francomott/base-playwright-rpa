"""Example RPA flow."""

from __future__ import annotations

from core.base_rpa import BaseRpa


class RpaSampleRpa(BaseRpa):
    """Structural example of a concrete RPA flow."""

    rpa_name = "rpa_sample"
    description = "Example flow used to validate the project infrastructure."
    enabled_by_default = True

    def execute(self) -> None:
        """Run a minimal non-business flow."""
        self.logger.info("Opening base URL for infrastructure validation.")
        self.browser_session.page.goto(self.settings.base_url)
        self.browser_session.screenshot("initial_page")
        self.logger.info("Sample RPA completed without RPA-specific business logic.")
