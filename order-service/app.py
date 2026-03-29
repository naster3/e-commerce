"""Compatibility entrypoint for the native FastAPI order service."""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

SERVICE_ROOT = Path(__file__).resolve().parent
ROOT_DIR = SERVICE_ROOT.parent

def _prioritize_path(path: Path) -> None:
    path_str = str(path)
    if path_str in sys.path:
        sys.path.remove(path_str)
    sys.path.insert(0, path_str)


_prioritize_path(ROOT_DIR)
_prioritize_path(SERVICE_ROOT)


def _load_fastapi_module():
    module_name = "order_service_fastapi_app_module"
    existing = sys.modules.get(module_name)
    if existing is not None:
        return existing

    spec = importlib.util.spec_from_file_location(module_name, SERVICE_ROOT / "fastapi" / "app.py")
    if spec is None or spec.loader is None:
        raise RuntimeError("Cannot load order FastAPI app module")

    module = importlib.util.module_from_spec(spec)
    sys.modules[module_name] = module
    spec.loader.exec_module(module)
    return module


def create_app():
    module = _load_fastapi_module()
    return module.create_app()


def get_runtime_settings() -> tuple[str, int, bool]:
    config_spec = importlib.util.spec_from_file_location(
        "order_service_config_module",
        SERVICE_ROOT / "config.py",
    )
    if config_spec is None or config_spec.loader is None:
        raise RuntimeError("Cannot load order-service config module")

    config_module = importlib.util.module_from_spec(config_spec)
    config_spec.loader.exec_module(config_module)
    service_config = config_module.get_config()
    return service_config.HOST, service_config.PORT, service_config.DEBUG


app = create_app()


if __name__ == "__main__":
    import uvicorn

    host, port, debug = get_runtime_settings()
    uvicorn.run(app, host=host, port=port, reload=debug)
