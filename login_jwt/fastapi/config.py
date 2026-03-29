"""Configuration bridge for native FastAPI auth service."""

from __future__ import annotations

from typing import Any

from login_jwt.core.config import get_config


def get_settings(config_name: str | None = None) -> Any:
    return get_config(config_name)
