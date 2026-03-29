"""Compatibility alias for tooling that still imports fastapi_app.py."""

from app import app, create_app, get_runtime_settings

__all__ = ["app", "create_app", "get_runtime_settings"]
