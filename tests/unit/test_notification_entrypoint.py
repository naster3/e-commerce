from __future__ import annotations

import runpy
import sys
from pathlib import Path

from shared.runtime import load_module_from_file


ROOT = Path(__file__).resolve().parents[2]


def _load_module(module_name: str, file_path: Path):
    sys.modules.pop(module_name, None)
    return load_module_from_file(module_name, file_path, reuse_existing=False)


def test_notification_app_module_uses_factory_import_string_for_uvicorn(monkeypatch):
    captured: dict[str, object] = {}
    module_name = "notification_service_entrypoint_for_test"

    monkeypatch.setenv("APP_ENV", "development")
    monkeypatch.setenv("SECRET_KEY", "test-secret-key-with-min-32-bytes")
    monkeypatch.setenv("JWT_SECRET_KEY", "test-jwt-secret-key-with-min-32-bytes")
    monkeypatch.setenv("JWT_ALGORITHM", "HS256")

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

    entrypoint = _load_module(module_name, ROOT / "notification-service" / "app.py")
    expected_host, expected_port, expected_debug = entrypoint.get_runtime_settings()

    sys.modules.pop(module_name, None)
    runpy.run_path(str(ROOT / "notification-service" / "app.py"), run_name="__main__")

    assert captured == {
        "app_path": "app:create_app",
        "host": expected_host,
        "port": expected_port,
        "reload": expected_debug,
        "factory": True,
        "app_dir": str(ROOT / "notification-service"),
    }
