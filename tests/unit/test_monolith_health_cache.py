from __future__ import annotations

import importlib
import sys

from fastapi import FastAPI
from fastapi.testclient import TestClient


def test_monolith_health_probe_uses_lightweight_asgi_call():
    app_module = importlib.import_module("monolith_fastapi.app")

    service_app = FastAPI()

    @service_app.get("/health")
    async def health():
        return {"status": "ok"}

    mount = app_module.ServiceMount(
        name="auth",
        mount_path="/auth",
        app_factory=lambda: service_app,
        health_path="/health",
    )

    ok, status_code, error = app_module._probe_service_health(service_app, mount)

    assert ok is True
    assert status_code == 200
    assert error is None


def test_monolith_health_uses_cached_snapshot(monkeypatch):
    monkeypatch.setenv("JWT_SECRET", "test-secret")
    monkeypatch.setenv("JWT_SECRET_KEY", "test-secret")
    monkeypatch.setenv("SECRET_KEY", "test-secret")
    monkeypatch.setenv("MONOLITH_STRICT_STARTUP", "false")
    monkeypatch.setenv("MONOLITH_EAGER_APP_BOOTSTRAP", "false")
    monkeypatch.setenv("MONOLITH_HEALTH_CACHE_TTL_SECONDS", "60")

    sys.modules.pop("monolith_fastapi.app", None)
    app_module = importlib.import_module("monolith_fastapi.app")

    fake_service_app = FastAPI()
    fake_mounts = {
        name: app_module.ServiceMount(
            name=name,
            mount_path=f"/{name}",
            app_factory=lambda: fake_service_app,
            health_path="/health",
        )
        for name in ("auth", "catalog", "cart", "orders", "notifications", "payments")
    }

    probe_calls: list[str] = []

    def fake_probe(_service_app, mount):
        probe_calls.append(mount.name)
        return True, 200, None

    monkeypatch.setattr(app_module, "_probe_service_health", fake_probe)
    monkeypatch.setattr(app_module, "_build_mounts", lambda: fake_mounts)

    client = TestClient(app_module.create_application())

    first = client.get("/health")
    second = client.get("/health")

    assert first.status_code == 200
    assert second.status_code == 200
    assert first.json()["status"] == "healthy"
    assert second.json()["status"] == "healthy"
    assert len(probe_calls) == 6


def test_monolith_health_exposes_service_load_error_details(monkeypatch):
    monkeypatch.setenv("JWT_SECRET", "test-secret")
    monkeypatch.setenv("JWT_SECRET_KEY", "test-secret")
    monkeypatch.setenv("SECRET_KEY", "test-secret")
    monkeypatch.setenv("MONOLITH_STRICT_STARTUP", "false")
    monkeypatch.setenv("MONOLITH_EAGER_APP_BOOTSTRAP", "false")
    monkeypatch.setenv("MONOLITH_HEALTH_CACHE_TTL_SECONDS", "60")

    sys.modules.pop("monolith_fastapi.app", None)
    app_module = importlib.import_module("monolith_fastapi.app")

    fake_service_app = FastAPI()

    def fail_to_load():
        raise RuntimeError("boom notification config")

    fake_mounts = {
        "auth": app_module.ServiceMount(
            name="auth",
            mount_path="/auth",
            app_factory=lambda: fake_service_app,
            health_path="/health",
        ),
        "notifications": app_module.ServiceMount(
            name="notifications",
            mount_path="/notifications",
            app_factory=fail_to_load,
            health_path="/api/v1/health",
        ),
    }

    monkeypatch.setattr(app_module, "_build_mounts", lambda: fake_mounts)
    monkeypatch.setattr(app_module, "_probe_service_health", lambda *_args, **_kwargs: (True, 200, None))

    client = TestClient(app_module.create_application())

    response = client.get("/health")

    assert response.status_code == 503
    payload = response.json()
    assert payload["status"] == "degraded"
    assert payload["services"]["notifications"]["status"] == "down"
    assert payload["services"]["notifications"]["error"] == "boom notification config"
