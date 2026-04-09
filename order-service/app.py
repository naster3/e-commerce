"""Compatibility entrypoint for the native FastAPI order service."""

from __future__ import annotations

from pathlib import Path

from shared.runtime import load_module_from_file, run_uvicorn_factory_app, runtime_settings_from_config

SERVICE_ROOT = Path(__file__).resolve().parent
ROOT_DIR = SERVICE_ROOT.parent


def _load_fastapi_module():
    module_name = "order_service_fastapi_app_module"
    return load_module_from_file(module_name, SERVICE_ROOT / "fastapi" / "app.py")


def create_app():
    module = _load_fastapi_module()
    return module.create_app()


def get_runtime_settings() -> tuple[str, int, bool]:
    config_module = load_module_from_file(
        "order_service_config_module",
        SERVICE_ROOT / "config.py",
    )
    service_config = config_module.get_config()
    return runtime_settings_from_config(service_config)


app = _load_fastapi_module().app


def run() -> None:
    host, port, debug = get_runtime_settings()
    run_uvicorn_factory_app(
        "app:create_app",
        host=host,
        port=port,
        reload=debug,
        app_dir=str(SERVICE_ROOT),
    )


if __name__ == "__main__":
    run()
