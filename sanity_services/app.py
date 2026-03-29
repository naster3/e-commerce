"""Compatibility entrypoint for the native FastAPI catalog service."""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[1]
SERVICE_ROOT = Path(__file__).resolve().parent

def _prioritize_path(path: Path) -> None:
    path_str = str(path)
    if path_str in sys.path:
        sys.path.remove(path_str)
    sys.path.insert(0, path_str)


_prioritize_path(ROOT_DIR)
_prioritize_path(SERVICE_ROOT)


def _load_fastapi_module():
    module_name = "sanity_catalog_fastapi_app_module"
    existing = sys.modules.get(module_name)
    if existing is not None:
        return existing

    spec = importlib.util.spec_from_file_location(module_name, SERVICE_ROOT / "fastapi" / "app.py")
    if spec is None or spec.loader is None:
        raise RuntimeError("Cannot load catalog FastAPI app module")

    module = importlib.util.module_from_spec(spec)
    sys.modules[module_name] = module
    spec.loader.exec_module(module)
    return module


def create_app():
    module = _load_fastapi_module()
    return module.create_app()


app = create_app()


if __name__ == "__main__":
    import uvicorn

    module = _load_fastapi_module()
    config = module.Config
    print("=" * 50)
    print("Sanity Products API")
    print("=" * 50)
    print(f"Host: {config.HOST}")
    print(f"Port: {config.PORT}")
    print(f"Debug: {config.DEBUG}")
    print(f"Sanity Project: {config.SANITY_PROJECT_ID}")
    print(f"Dataset: {config.SANITY_DATASET}")
    print("=" * 50)
    uvicorn.run(app, host=config.HOST, port=config.PORT, reload=config.DEBUG)
