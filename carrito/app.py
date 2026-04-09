"""Entrypoint publico del servicio de carrito."""

from __future__ import annotations

import os
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[1]

if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from carrito.fastapi.app import app as fastapi_app
from carrito.fastapi.app import create_app as build_fastapi_app
from shared.runtime import env_runtime_settings, run_uvicorn_factory_app, should_auto_create_schema


def _app_env(default: str = "production") -> str:
    return os.getenv("APP_ENV") or os.getenv("ENVIRONMENT") or default


def _schema_guard_reference() -> bool:
    return should_auto_create_schema(
        _app_env(),
        service_flag="SHOPPING_AUTO_CREATE_SCHEMA",
    )


def create_app():
    _schema_guard_reference()
    return build_fastapi_app()


def get_runtime_settings() -> tuple[str, int, bool]:
    return env_runtime_settings(
        app_env=_app_env(),
        host_keys=("APP_HOST", "HOST"),
        port_keys=("APP_PORT", "PORT"),
        debug_keys=("APP_DEBUG", "DEBUG"),
        default_port=5000,
    )


def run() -> None:
    host, port, debug = get_runtime_settings()
    run_uvicorn_factory_app(
        "carrito.app:create_app",
        host=host,
        port=port,
        reload=debug,
        app_dir=str(ROOT_DIR),
    )


app = fastapi_app


if __name__ == "__main__":
    run()
