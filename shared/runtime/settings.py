"""Helpers compartidos para resolver ajustes de runtime standalone."""

from __future__ import annotations

import os
from typing import Any, Iterable


def runtime_settings_from_config(config: Any) -> tuple[str, int, bool]:
    """Extrae `(host, port, debug)` desde un objeto de config ya cargado."""

    return config.HOST, config.PORT, config.DEBUG


def env_runtime_settings(
    *,
    app_env: str,
    host_keys: Iterable[str],
    port_keys: Iterable[str],
    debug_keys: Iterable[str],
    default_host: str = "127.0.0.1",
    default_port: int = 8000,
) -> tuple[str, int, bool]:
    """Resuelve `(host, port, debug)` usando variables de entorno."""

    host = _first_env(host_keys, default_host)
    port = int(_first_env(port_keys, str(default_port)))
    debug_default = "true" if app_env == "development" else "false"
    debug = _first_env(debug_keys, debug_default).lower() == "true"
    return host, port, debug


def _first_env(keys: Iterable[str], default: str) -> str:
    for key in keys:
        value = os.getenv(key)
        if value is not None:
            return value
    return default
