"""Helpers compartidos para resolver ajustes de runtime standalone."""

from __future__ import annotations

import os
from typing import Any, Iterable

from .flags import to_bool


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
    port_raw = _first_env(port_keys, str(default_port))
    assert host is not None
    assert port_raw is not None
    debug = to_bool(
        _first_env(debug_keys, None),
        default=app_env == "development",
    )
    return host, int(port_raw), debug


def _first_env(keys: Iterable[str], default: str | None) -> str | None:
    for key in keys:
        value = os.getenv(key)
        if value is not None:
            return value
    return default
