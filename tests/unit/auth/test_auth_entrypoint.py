from __future__ import annotations

import os
import runpy
import sys
from importlib import import_module

auth_entrypoint = import_module("login_jwt.app")


def test_login_jwt_app_module_uses_factory_import_string_for_uvicorn(monkeypatch):
    captured: dict[str, object] = {}

    monkeypatch.setenv("APP_ENV", "testing")

    def fake_run(app_path: str, *, host: str, port: int, reload: bool, factory: bool):
        captured.update(
            {
                "app_path": app_path,
                "host": host,
                "port": port,
                "reload": reload,
                "factory": factory,
            }
        )

    monkeypatch.setattr("uvicorn.run", fake_run)
    monkeypatch.setenv("PYTHONPATH", os.environ.get("PYTHONPATH", ""))

    expected_host, expected_port, expected_debug = auth_entrypoint.get_runtime_settings("testing")

    sys.modules.pop("login_jwt.app", None)
    runpy.run_module("login_jwt.app", run_name="__main__")

    assert captured == {
        "app_path": "login_jwt.app:create_app",
        "host": expected_host,
        "port": expected_port,
        "reload": expected_debug,
        "factory": True,
    }
