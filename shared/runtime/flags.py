"""Shared runtime/env flag helpers."""

from __future__ import annotations

import os


TRUE_VALUES = {"1", "true", "yes", "on"}


def to_bool(raw: str | None, default: bool = False) -> bool:
    """Convert string-like env value to bool."""
    if raw is None:
        return default
    return raw.strip().lower() in TRUE_VALUES


def env_flag(name: str, default: bool = False) -> bool:
    """Read boolean flag from environment."""
    return to_bool(os.getenv(name), default=default)


def can_start_in_debug_reloader(debug_enabled: bool) -> bool:
    """
    Avoid duplicate worker startup with the development reloader.
    Child process has WERKZEUG_RUN_MAIN=true.
    """
    if not debug_enabled:
        return True
    return os.environ.get("WERKZEUG_RUN_MAIN") == "true"
