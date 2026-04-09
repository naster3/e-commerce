"""Entrypoint standalone real del servicio de notificaciones.

Este archivo es la puerta de entrada pública para:
- ejecutar el servicio fuera del monolito,
- exponer `create_app` a tooling y contratos,
- y mantener visible el guard de bootstrap de esquema.

La composición HTTP vive en `http_api/app.py`, pero `app.py` es el entrypoint
estable del servicio y ya no depende de aliases como `fastapi_app.py`.
"""

from __future__ import annotations

import importlib
import sys
from contextlib import contextmanager
from pathlib import Path

from shared.runtime import load_module_from_file, run_uvicorn_factory_app, runtime_settings_from_config

ROOT_DIR = Path(__file__).resolve().parents[1]
SERVICE_ROOT = Path(__file__).resolve().parent


@contextmanager
def _service_import_scope():
    """Expone temporalmente el repo y la carpeta del servicio durante imports."""

    added_paths: list[str] = []
    for candidate in (str(ROOT_DIR), str(SERVICE_ROOT)):
        if candidate not in sys.path:
            sys.path.insert(0, candidate)
            added_paths.append(candidate)
    try:
        yield
    finally:
        for candidate in reversed(added_paths):
            if candidate in sys.path:
                sys.path.remove(candidate)


def _load_http_api_module():
    """Carga la composición HTTP propia del servicio."""

    module_name = "http_api.app"
    sys.modules.pop(module_name, None)
    sys.modules.pop("http_api", None)
    with _service_import_scope():
        return importlib.import_module(module_name)


def _schema_guard_reference() -> bool:
    from shared.runtime import should_auto_create_schema

    config_module = _load_config_module()
    return should_auto_create_schema(
        config_module.settings.APP_ENV,
        service_flag="NOTIFICATION_AUTO_CREATE_SCHEMA",
    )


def _load_config_module():
    module_name = "notification_service_config_module"
    with _service_import_scope():
        return load_module_from_file(module_name, SERVICE_ROOT / "config" / "settings.py")


def create_app():
    _schema_guard_reference()
    module = _load_http_api_module()
    return module.create_app()


def get_runtime_settings() -> tuple[str, int, bool]:
    config_module = _load_config_module()
    return runtime_settings_from_config(config_module.settings)


def run() -> None:
    host, port, debug = get_runtime_settings()
    run_uvicorn_factory_app(
        "app:create_app",
        host=host,
        port=port,
        reload=debug,
        app_dir=str(SERVICE_ROOT),
    )


app = _load_http_api_module().app


if __name__ == "__main__":
    run()
