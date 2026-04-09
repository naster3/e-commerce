"""Compatibility entrypoint for the native FastAPI catalog service."""

from __future__ import annotations

import sys
from pathlib import Path

from shared.http import LazyApplication
from shared.runtime import load_module_from_file, print_startup_banner, run_uvicorn_factory_app, runtime_settings_from_config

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
    return load_module_from_file(module_name, SERVICE_ROOT / "fastapi" / "app.py")


def create_app():
    module = _load_fastapi_module()
    return module.create_app()


app = LazyApplication(create_app)


def get_runtime_settings() -> tuple[str, int, bool]:
    module = _load_fastapi_module()
    config = module.Config
    return runtime_settings_from_config(config)


def run() -> None:
    module = _load_fastapi_module()
    config = module.Config
    print_startup_banner(
        "Sanity Products API",
        [
            ("Host", config.HOST),
            ("Port", config.PORT),
            ("Debug", config.DEBUG),
            ("Sanity Project", config.SANITY_PROJECT_ID),
            ("Dataset", config.SANITY_DATASET),
        ],
    )
    host, port, debug = get_runtime_settings()
    run_uvicorn_factory_app(
        "sanity_services.app:create_app",
        host=host,
        port=port,
        reload=debug,
        app_dir=str(ROOT_DIR),
    )


if __name__ == "__main__":
    run()
