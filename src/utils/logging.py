"""Logging formatter compatible with the existing project logging concept."""

from __future__ import annotations

import logging


class LoggerFormatter(logging.Formatter):
    """Apply a compact format for standard logs and a richer one for errors."""

    default_format = "%(asctime)s | %(levelname)s | %(name)s | %(message)s"
    error_format = (
        "%(asctime)s | %(levelname)s | %(name)s | %(module)s.%(funcName)s:%(lineno)d | %(message)s"
    )

    def format(self, record: logging.LogRecord) -> str:
        """Format each record according to severity."""
        pattern = self.error_format if record.levelno >= logging.ERROR else self.default_format
        formatter = logging.Formatter(pattern, datefmt="%Y-%m-%d %H:%M:%S")
        return formatter.format(record)
