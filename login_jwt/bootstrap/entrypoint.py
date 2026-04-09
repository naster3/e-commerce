"""Punto de entrada principal de bootstrap para ``login_jwt``."""

from __future__ import annotations

import os
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[2]
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from login_jwt.api.app import create_app as create_api_app
from login_jwt.config.settings import get_config
from shared.http import LazyApplication
from shared.runtime import runtime_settings_from_config, should_auto_create_schema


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
    return create_api_app(resolved_config, router_prefix=router_prefix)


def get_runtime_settings(config_name: str | None = None) -> tuple[str, int, bool]:
    """Expone host, puerto y debug para arrancar Uvicorn de forma consistente."""

    service_config = get_config(_config_name(config_name))
    return runtime_settings_from_config(service_config)


app = LazyApplication(create_app)
