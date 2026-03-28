"""Registry for available RPA classes."""

from __future__ import annotations

from typing import Type

from core.base_rpa import BaseRpa
from rpas.rpa_sample import RpaSampleRpa


class RpaRegistry:
    """Provide a simple, explicit registry for available flows."""

    def __init__(self) -> None:
        self._registry: dict[str, Type[BaseRpa]] = {
            RpaSampleRpa.rpa_name: RpaSampleRpa,
        }

    def get(self, rpa_name: str) -> Type[BaseRpa]:
        """Return an RPA class by name."""
        try:
            return self._registry[rpa_name]
        except KeyError as error:
            available = ", ".join(sorted(self._registry))
            raise ValueError(f"Unknown RPA '{rpa_name}'. Available: {available}.") from error

    def list_names(self) -> list[str]:
        """Return the registered RPA names."""
        return sorted(self._registry)

    def all(self) -> dict[str, Type[BaseRpa]]:
        """Return the whole registry mapping."""
        return dict(self._registry)
