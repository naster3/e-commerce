"""Punto de entrada principal de bootstrap para ``login_jwt``.

Este modulo es la fachada publica del servicio para:
- crear la app FastAPI,
- resolver el entorno activo,
- exponer la configuracion minima de runtime,
- y mantener visible el guard de auto-creacion de schema.

La composicion HTTP real vive en ``login_jwt.api.app``, pero este archivo
centraliza el arranque para standalone, gateway y tests.
"""

from __future__ import annotations

import os

from login_jwt.api.app import create_app as create_api_app
from login_jwt.config.settings import get_config
from shared.http import LazyApplication
from shared.runtime import runtime_settings_from_config, should_auto_create_schema


def _config_name(config_name: str | None = None) -> str:
    """Resolver el nombre final del entorno con prioridad explicita."""

    return config_name or os.getenv("APP_ENV") or os.getenv("ENVIRONMENT") or "production"


def _schema_guard_reference(config_name: str | None = None) -> bool:
    """Mantener visible la decision de auto-crear schema en bootstrap."""

    return should_auto_create_schema(
        _config_name(config_name),
        service_flag="AUTH_AUTO_CREATE_SCHEMA",
    )


def create_app(config_name: str | None = None, *, router_prefix: str = "/auth"):
    """Construir la app del servicio auth a partir del entorno resuelto.

    El factory de bootstrap no recrea logica HTTP; solo resuelve el entorno,
    activa el guard de schema y delega la composicion final al app factory.
    """

    resolved_config = _config_name(config_name)
    _schema_guard_reference(resolved_config)
    return create_api_app(resolved_config, router_prefix=router_prefix)


def get_runtime_settings(config_name: str | None = None) -> tuple[str, int, bool]:
    """Expone host, puerto y debug para arrancar Uvicorn de forma consistente."""

    service_config = get_config(_config_name(config_name))
    return runtime_settings_from_config(service_config)


# ``LazyApplication`` evita construir la app completa en import y mantiene el
# entrypoint seguro para tooling, tests y autoreload.
app = LazyApplication(create_app)
