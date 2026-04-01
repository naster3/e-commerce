"""Compatibility entrypoint for the native FastAPI payment service."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[2]
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from shared.runtime import should_auto_create_schema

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


app = create_app()


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host=settings.HOST, port=settings.PORT, reload=settings.DEBUG)
