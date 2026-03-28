"""Execution result model."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime


@dataclass(slots=True)
class ExecutionResult:
    """Represent the outcome of a single RPA execution."""

    run_id: str
    rpa_name: str
    environment: str
    started_at: datetime
    finished_at: datetime
    success: bool
    error_message: str | None = None

    @property
    def duration_seconds(self) -> float:
        """Return the execution duration in seconds."""
        return max((self.finished_at - self.started_at).total_seconds(), 0.0)
