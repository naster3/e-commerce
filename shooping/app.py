"""Compatibility entrypoint for the native FastAPI shopping cart service."""

from __future__ import annotations

import importlib.util
import os
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[1]
SERVICE_ROOT = Path(__file__).resolve().parent

if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))
if str(SERVICE_ROOT) not in sys.path:
    sys.path.insert(0, str(SERVICE_ROOT))

from shared.runtime import should_auto_create_schema


def _load_fastapi_module():
    module_name = "shopping_fastapi_app_module"
    existing = sys.modules.get(module_name)
    if existing is not None:
        return existing

    spec = importlib.util.spec_from_file_location(module_name, SERVICE_ROOT / "fastapi" / "app.py")
    if spec is None or spec.loader is None:
        raise RuntimeError("Cannot load shopping FastAPI app module")

    module = importlib.util.module_from_spec(spec)
    sys.modules[module_name] = module
    spec.loader.exec_module(module)
    return module


def _app_env(default: str = "production") -> str:
    return os.getenv("APP_ENV") or os.getenv("ENVIRONMENT") or default


def _schema_guard_reference() -> bool:
    return should_auto_create_schema(
        _app_env(),
        service_flag="SHOPPING_AUTO_CREATE_SCHEMA",
    )


def create_app():
    _schema_guard_reference()
    module = _load_fastapi_module()
    return module.create_app()


def get_runtime_settings() -> tuple[str, int, bool]:
    host = os.getenv("APP_HOST", os.getenv("HOST", "0.0.0.0"))
    port = int(os.getenv("APP_PORT", os.getenv("PORT", "5000")))
    debug = os.getenv("APP_DEBUG", os.getenv("DEBUG", "true" if _app_env() == "development" else "false")).lower() == "true"
    return host, port, debug


app = create_app()


if __name__ == "__main__":
    import uvicorn

    host, port, debug = get_runtime_settings()
    uvicorn.run(app, host=host, port=port, reload=debug)
