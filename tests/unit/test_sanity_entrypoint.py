from __future__ import annotations

import sys
from pathlib import Path

from shared.runtime import load_module_from_file


ROOT = Path(__file__).resolve().parents[2]
SERVICE_ROOT = ROOT / "sanity_services"


def _load_module(module_name: str, file_path: Path):
    sys.modules.pop(module_name, None)
    return load_module_from_file(module_name, file_path, reuse_existing=False)


def test_sanity_run_module_uses_factory_import_string_for_uvicorn(monkeypatch):
    captured: dict[str, object] = {}

    monkeypatch.setenv("SANITY_PROJECT_ID", "demo-project")
    monkeypatch.setenv("SANITY_TOKEN", "demo-token")
    monkeypatch.setenv("SANITY_DATASET", "production")
    monkeypatch.setenv("DEBUG", "false")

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

    module = _load_module("sanity_service_entrypoint_for_test", SERVICE_ROOT / "app.py")
    module.run()

    assert captured == {
        "app_path": "sanity_services.app:create_app",
        "host": module.get_runtime_settings()[0],
        "port": module.get_runtime_settings()[1],
        "reload": module.get_runtime_settings()[2],
        "factory": True,
        "app_dir": str(ROOT),
    }
