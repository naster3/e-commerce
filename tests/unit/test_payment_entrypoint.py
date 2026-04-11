from __future__ import annotations

import importlib
import sys
from pathlib import Path

from shared.runtime import load_module_from_file


ROOT = Path(__file__).resolve().parents[2]
SERVICE_ROOT = ROOT / "payment-service"


def _load_module(module_name: str, file_path: Path):
    sys.modules.pop(module_name, None)
    return load_module_from_file(module_name, file_path, reuse_existing=False)


def _drop_payment_app_package() -> None:
    for module_name in list(sys.modules.keys()):
        if module_name == "app" or module_name.startswith("app."):
            sys.modules.pop(module_name, None)


def test_payment_run_module_uses_factory_import_string_for_uvicorn(monkeypatch):
    captured: dict[str, object] = {}

    monkeypatch.setenv("ENVIRONMENT", "development")
    monkeypatch.setenv("JWT_SECRET_KEY", "test-jwt-secret-key-with-min-32-bytes")
    monkeypatch.setenv("SECRET_KEY", "test-secret-key-with-min-32-bytes")

    def fake_run(app_path: str, *, host: str, port: int, reload: bool, factory: bool, app_dir: str):
        captured.update(
            {
                "app_path": app_path,
                "host": host,
                "port": port,
                "reload": reload,
                "factory": factory,
                "app_dir": app_dir,
            }
        )

    monkeypatch.setattr("uvicorn.run", fake_run)

    module = _load_module("payment_service_run_entrypoint_for_test", SERVICE_ROOT / "run.py")
    module.run()

    assert captured == {
        "app_path": "entrypoint:create_app",
        "host": getattr(module.settings, "HOST", "127.0.0.1"),
        "port": module.settings.PORT,
        "reload": module.settings.DEBUG,
        "factory": True,
        "app_dir": str(SERVICE_ROOT),
    }


def test_payment_compat_entrypoint_uses_factory_import_string_for_uvicorn(monkeypatch):
    captured: dict[str, object] = {}

    monkeypatch.setenv("ENVIRONMENT", "development")
    monkeypatch.setenv("JWT_SECRET_KEY", "test-jwt-secret-key-with-min-32-bytes")
    monkeypatch.setenv("SECRET_KEY", "test-secret-key-with-min-32-bytes")
    monkeypatch.syspath_prepend(str(SERVICE_ROOT))

    def fake_run(app_path: str, *, host: str, port: int, reload: bool, factory: bool, app_dir: str):
        captured.update(
            {
                "app_path": app_path,
                "host": host,
                "port": port,
                "reload": reload,
                "factory": factory,
                "app_dir": app_dir,
            }
        )

    monkeypatch.setattr("uvicorn.run", fake_run)

    _drop_payment_app_package()
    module = importlib.import_module("app.app")
    module.run()

    assert captured == {
        "app_path": "app.app:create_app",
        "host": getattr(module.settings, "HOST", "127.0.0.1"),
        "port": module.settings.PORT,
        "reload": module.settings.DEBUG,
        "factory": True,
        "app_dir": str(SERVICE_ROOT),
    }
