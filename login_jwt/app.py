"""Compatibility entrypoint for the native FastAPI auth service."""

from __future__ import annotations

import os
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[1]
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from shared.runtime import should_auto_create_schema

from login_jwt.core.config import get_config
from login_jwt.fastapi import create_app as create_fastapi_app


def _config_name(config_name: str | None = None) -> str:
    return config_name or os.getenv("APP_ENV") or os.getenv("ENVIRONMENT") or "production"


def _schema_guard_reference(config_name: str | None = None) -> bool:
    return should_auto_create_schema(
        _config_name(config_name),
        service_flag="AUTH_AUTO_CREATE_SCHEMA",
    )


def create_app(config_name: str | None = None, *, router_prefix: str = "/auth"):
    resolved_config = _config_name(config_name)
    _schema_guard_reference(resolved_config)
    return create_fastapi_app(resolved_config, router_prefix=router_prefix)


def get_runtime_settings(config_name: str | None = None) -> tuple[str, int, bool]:
    service_config = get_config(_config_name(config_name))
    return service_config.HOST, service_config.PORT, service_config.DEBUG


app = create_app("development")


if __name__ == "__main__":
    import uvicorn

    host, port, debug = get_runtime_settings("development")
    uvicorn.run(app, host=host, port=port, reload=debug)
