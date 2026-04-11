"""Entrypoint publico del servicio de carrito."""

from __future__ import annotations

import os
from pathlib import Path

from shared.http import LazyApplication
from shared.runtime import (
    env_runtime_settings,
    load_module_from_file,
    run_uvicorn_factory_app,
    should_auto_create_schema,
)

ROOT_DIR = Path(__file__).resolve().parents[1]
SERVICE_ROOT = Path(__file__).resolve().parent


def _load_fastapi_module():
    module_name = "cart_fastapi_app_module"
    return load_module_from_file(module_name, SERVICE_ROOT / "fastapi" / "app.py")


def _app_env(default: str = "production") -> str:
    return os.getenv("APP_ENV") or os.getenv("ENVIRONMENT") or default


def _schema_guard_reference() -> bool:
    return should_auto_create_schema(
        _app_env(),
        service_flag="SHOPPING_AUTO_CREATE_SCHEMA",
    )


def create_app():
    _schema_guard_reference()
    return _load_fastapi_module().create_app()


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


app = LazyApplication(create_app)


if __name__ == "__main__":
    run()
