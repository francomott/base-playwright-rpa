"""Execution context for one isolated flow run."""

from __future__ import annotations

import logging
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path

from config.environment_settings import EnvironmentSettings
from core.project_paths import ProjectPaths


@dataclass(slots=True)
class ExecutionContext:
    """Capture metadata and resources for one isolated run."""

    run_id: str
    rpa_name: str
    environment: str
    started_at: datetime
    project_paths: ProjectPaths
    settings: EnvironmentSettings
    log_directory: Path
    screenshot_directory: Path
    logger: logging.Logger

    @property
    def log_file(self) -> Path:
        """Return the default log file path for this run."""
        return self.log_directory / f"{self.run_id}.log"
