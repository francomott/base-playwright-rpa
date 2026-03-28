"""Centralized logger creation."""

from __future__ import annotations

import logging
from pathlib import Path

from utils.logging import LoggerFormatter


class LoggerFactory:
    """Create run-aware loggers with file and console handlers."""

    def __init__(self, project_paths: object, log_level: str) -> None:
        self.project_paths = project_paths
        self.log_level = self._resolve_log_level(log_level)

    def create_logger(self, rpa_name: str, run_id: str, log_directory: Path) -> logging.Logger:
        """Create a logger dedicated to one isolated execution."""
        logger_name = f"rpa.{rpa_name}.{run_id}"
        logger = logging.getLogger(logger_name)
        logger.setLevel(self.log_level)
        logger.propagate = False
        self.close_logger(logger)

        formatter = LoggerFormatter()
        file_handler = logging.FileHandler(log_directory / f"{run_id}.log", encoding="utf-8")
        file_handler.setFormatter(formatter)
        file_handler.setLevel(self.log_level)

        console_handler = logging.StreamHandler()
        console_handler.setFormatter(formatter)
        console_handler.setLevel(self.log_level)

        logger.addHandler(file_handler)
        logger.addHandler(console_handler)
        return logger

    @staticmethod
    def close_logger(logger: logging.Logger) -> None:
        """Close and detach all handlers from a logger."""
        for handler in list(logger.handlers):
            handler.flush()
            handler.close()
            logger.removeHandler(handler)

    @staticmethod
    def _resolve_log_level(log_level: str) -> int:
        """Convert a log level name into the logging module constant."""
        return getattr(logging, log_level.upper(), logging.INFO)
