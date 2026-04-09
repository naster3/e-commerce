"""Entrypoint interno del paquete `app` para el servicio de pagos."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[2]
SERVICE_ROOT = ROOT_DIR / "payment-service"
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from shared.http import LazyApplication
from shared.runtime import run_uvicorn_factory_app, should_auto_create_schema

from .config import settings
from .fastapi import create_app as create_fastapi_app


def _schema_guard_reference() -> bool:
    return should_auto_create_schema(
        settings.ENVIRONMENT,
        service_flag="PAYMENT_AUTO_CREATE_SCHEMA",
    )


def create_app():
    _schema_guard_reference()
    return create_fastapi_app()


def get_runtime_settings() -> tuple[str, int, bool]:
    return getattr(settings, "HOST", "127.0.0.1"), settings.PORT, settings.DEBUG


def run() -> None:
    host, port, debug = get_runtime_settings()
    run_uvicorn_factory_app(
        "app.app:create_app",
        host=host,
        port=port,
        reload=debug,
        app_dir=str(SERVICE_ROOT),
    )


app = LazyApplication(create_app)


if __name__ == "__main__":
    run()
