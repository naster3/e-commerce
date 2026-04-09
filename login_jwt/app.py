"""Entrypoint publico y compatible de ``login_jwt``.

Este modulo sigue existiendo porque:
- el monolito lo carga directamente por archivo,
- algunos tests de contratos inspeccionan este archivo,
- y los consumidores externos esperan `login_jwt.app:create_app`.

La implementacion real vive en ``login_jwt.bootstrap.entrypoint``, pero aqui
dejamos un wrapper fino que conserva el contrato historico sin reintroducir
la estructura legacy anterior.
"""

from __future__ import annotations

import os
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[1]
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from shared.runtime import should_auto_create_schema

from login_jwt.bootstrap.entrypoint import LazyApplication, get_runtime_settings
from login_jwt.bootstrap.entrypoint import create_app as _bootstrap_create_app

__all__ = ["LazyApplication", "app", "create_app", "get_runtime_settings"]


def _config_name(config_name: str | None = None) -> str:
    return config_name or os.getenv("APP_ENV") or os.getenv("ENVIRONMENT") or "production"


def _schema_guard_reference(config_name: str | None = None) -> bool:
    """Mantiene visible el guard de schema para contratos y tooling."""

    return should_auto_create_schema(
        _config_name(config_name),
        service_flag="AUTH_AUTO_CREATE_SCHEMA",
    )


def create_app(config_name: str | None = None, *, router_prefix: str = "/auth"):
    """Delegacion publica hacia el bootstrap real del servicio."""

    resolved_config = _config_name(config_name)
    _schema_guard_reference(resolved_config)
    return _bootstrap_create_app(resolved_config, router_prefix=router_prefix)


app = LazyApplication(create_app)


if __name__ == "__main__":
    import uvicorn

    host, port, debug = get_runtime_settings()
    uvicorn.run(
        "login_jwt.app:create_app",
        host=host,
        port=port,
        reload=debug,
        factory=True,
    )
