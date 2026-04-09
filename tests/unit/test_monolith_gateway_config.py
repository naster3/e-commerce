from __future__ import annotations

import importlib
import sys

from fastapi import FastAPI


def test_monolith_auth_loader_uses_monolith_auth_env(monkeypatch):
    monkeypatch.setenv("APP_ENV", "production")
    monkeypatch.setenv("MONOLITH_AUTH_ENV", "testing")

    sys.modules.pop("monolith_fastapi.service_loader", None)
    service_loader = importlib.import_module("monolith_fastapi.service_loader")

    captured: dict[str, object] = {}

    def fake_load_service_app(**kwargs):
        captured.update(kwargs)
        return FastAPI()

    monkeypatch.setattr(service_loader, "load_service_app", fake_load_service_app)

    service_loader.load_auth_app()

    app_builder = captured["app_builder"]
    fake_module = type(
        "FakeAuthModule",
        (),
        {"create_app": lambda self, env_name, router_prefix="": (env_name, router_prefix)},
    )()

    assert app_builder(fake_module) == ("testing", "")


def test_monolith_gateway_uses_configured_cors_origins(monkeypatch):
    monkeypatch.setenv("JWT_SECRET", "test-secret")
    monkeypatch.setenv("JWT_SECRET_KEY", "test-secret")
    monkeypatch.setenv("SECRET_KEY", "test-secret")
    monkeypatch.setenv("MONOLITH_STRICT_STARTUP", "false")
    monkeypatch.setenv("MONOLITH_EAGER_APP_BOOTSTRAP", "false")
    monkeypatch.setenv("CORS_ORIGINS", "https://shop.example.com,https://admin.example.com")

    sys.modules.pop("monolith_fastapi.app", None)
    app_module = importlib.import_module("monolith_fastapi.app")

    fake_service_app = FastAPI()
    fake_mounts = {
        "auth": app_module.ServiceMount(
            name="auth",
            mount_path="/auth",
            app_factory=lambda: fake_service_app,
            health_path="/health",
        )
    }

    monkeypatch.setattr(app_module, "_build_mounts", lambda: fake_mounts)

    app = app_module.create_application()
    cors_middleware = next(middleware for middleware in app.user_middleware if middleware.cls.__name__ == "CORSMiddleware")

    assert cors_middleware.kwargs["allow_origins"] == [
        "https://shop.example.com",
        "https://admin.example.com",
    ]
    assert cors_middleware.kwargs["allow_origin_regex"] is None
