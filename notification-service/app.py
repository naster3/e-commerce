"""Compatibility entrypoint for the native FastAPI notification service."""

from __future__ import annotations

import importlib.util
import sys
from contextlib import contextmanager
from pathlib import Path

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


def _load_fastapi_module():
    module_name = "notification_service_fastapi_app_module"
    existing = sys.modules.get(module_name)
    if existing is not None:
        return existing

    spec = importlib.util.spec_from_file_location(module_name, SERVICE_ROOT / "fastapi" / "app.py")
    if spec is None or spec.loader is None:
        raise RuntimeError("Cannot load notification FastAPI app module")

    module = importlib.util.module_from_spec(spec)
    sys.modules[module_name] = module
    with _service_import_scope():
        spec.loader.exec_module(module)
    return module


def _schema_guard_reference() -> bool:
    from shared.runtime import should_auto_create_schema

    config_module = _load_config_module()
    return should_auto_create_schema(
        config_module.settings.APP_ENV,
        service_flag="NOTIFICATION_AUTO_CREATE_SCHEMA",
    )


def _load_config_module():
    module_name = "notification_service_config_module"
    existing = sys.modules.get(module_name)
    if existing is not None:
        return existing

    spec = importlib.util.spec_from_file_location(module_name, SERVICE_ROOT / "config" / "settings.py")
    if spec is None or spec.loader is None:
        raise RuntimeError("Cannot load notification service settings module")

    module = importlib.util.module_from_spec(spec)
    sys.modules[module_name] = module
    with _service_import_scope():
        spec.loader.exec_module(module)
    return module


def create_app():
    _schema_guard_reference()
    module = _load_fastapi_module()
    return module.create_app()


def get_runtime_settings() -> tuple[str, int, bool]:
    config_module = _load_config_module()
    settings = config_module.settings
    return settings.HOST, settings.PORT, settings.DEBUG


app = _load_fastapi_module().app


if __name__ == "__main__":
    import uvicorn

    host, port, debug = get_runtime_settings()
    uvicorn.run(
        "app:create_app",
        host=host,
        port=port,
        reload=debug,
        factory=True,
        app_dir=str(SERVICE_ROOT),
    )
