"""Filesystem path helpers for the project."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from pathlib import Path


@dataclass(frozen=True)
class ProjectPaths:
    """Centralize project filesystem paths and run-specific artifact locations."""

    root: Path

    @property
    def src(self) -> Path:
        return self.root / "src"

    @property
    def configs(self) -> Path:
        return self.root / "configs"

    @property
    def docs(self) -> Path:
        return self.root / "docs"

    @property
    def logs(self) -> Path:
        return self.src / "logs"

    @property
    def screenshots(self) -> Path:
        return self.src / "screenshots"

    @property
    def rpas(self) -> Path:
        return self.src / "rpas"

    @property
    def services(self) -> Path:
        return self.src / "services"

    @property
    def utils(self) -> Path:
        return self.src / "utils"

    def ensure_base_directories(self) -> None:
        """Create the base directories used by the project."""
        for path in (
            self.configs,
            self.docs,
            self.logs,
            self.screenshots,
            self.rpas,
            self.services,
            self.utils,
        ):
            path.mkdir(parents=True, exist_ok=True)

    def build_run_log_directory(self, rpa_name: str, started_at: datetime) -> Path:
        """Return the run-specific log directory."""
        return self.logs / rpa_name / started_at.strftime("%Y-%m-%d")

    def build_run_screenshot_directory(self, rpa_name: str, started_at: datetime, run_id: str) -> Path:
        """Return the run-specific screenshot directory."""
        return self.screenshots / rpa_name / started_at.strftime("%Y-%m-%d") / run_id
