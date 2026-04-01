"""Compatibility proxy for the moved FastAPI app factory.

Older tests and modules patch ``login_jwt.fastapi.app.get_settings`` directly.
This wrapper preserves that behavior while delegating the real implementation to
``login_jwt.fastapi.api.app``.
"""

from __future__ import annotations

from .api import app as api_app_module
from .config import get_settings


def create_app(config_name: str | None = None, *, router_prefix: str = "/auth"):
    """Delegate to the real app factory while honoring wrapper-level monkeypatches."""

    api_app_module.get_settings = get_settings
    return api_app_module.create_app(config_name, router_prefix=router_prefix)


__all__ = ["create_app", "get_settings"]
