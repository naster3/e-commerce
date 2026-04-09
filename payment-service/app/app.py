"""Compatibility entrypoint for the native FastAPI payment service."""

from __future__ import annotations

import sys
import threading
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[2]
SERVICE_ROOT = ROOT_DIR / "payment-service"
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from shared.runtime import should_auto_create_schema

from .config import settings
from .fastapi import create_app as create_fastapi_app


class LazyApplication:
    def __init__(self, builder):
        self._builder = builder
        self._app = None
        self._lock = threading.Lock()

    def _get_app(self):
        app = self._app
        if app is not None:
            return app

        with self._lock:
            if self._app is None:
                self._app = self._builder()
            return self._app

    async def __call__(self, scope, receive, send):
        app = self._get_app()
        await app(scope, receive, send)

    def __getattr__(self, item):
        return getattr(self._get_app(), item)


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
    import uvicorn

    host, port, debug = get_runtime_settings()
    uvicorn.run(
        "app.app:create_app",
        host=host,
        port=port,
        reload=debug,
        factory=True,
        app_dir=str(SERVICE_ROOT),
    )


app = LazyApplication(create_app)


if __name__ == "__main__":
    run()
