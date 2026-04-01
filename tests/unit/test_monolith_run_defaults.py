from __future__ import annotations

import os
import runpy


def test_monolith_run_defaults_to_port_5000(monkeypatch):
    captured: dict[str, object] = {}

    monkeypatch.delenv("MONOLITH_PORT", raising=False)
    monkeypatch.delenv("MONOLITH_HOST", raising=False)
    monkeypatch.delenv("MONOLITH_DEBUG", raising=False)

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

    runpy.run_module("monolith_fastapi.run", run_name="__main__")

    assert captured == {
        "app_path": "monolith_fastapi.app:application",
        "host": "0.0.0.0",
        "port": 5000,
        "reload": True,
        "factory": False,
    }
