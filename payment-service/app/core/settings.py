"""Compatibility settings entrypoint."""

from ..config.settings import (
    AzulConfig,
    DatabaseConfig,
    Settings,
    StripeConfig,
    settings,
)

__all__ = [
    "DatabaseConfig",
    "StripeConfig",
    "AzulConfig",
    "Settings",
    "settings",
]

