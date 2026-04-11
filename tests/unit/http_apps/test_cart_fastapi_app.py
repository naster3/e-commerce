from __future__ import annotations

import sys
from pathlib import Path

from fastapi.testclient import TestClient
from shared.runtime import load_module_from_file

ROOT = Path(__file__).resolve().parents[3]


def _load_module(module_name: str, file_path: Path):
    sys.modules.pop(module_name, None)
    return load_module_from_file(module_name, file_path, reuse_existing=False)


def test_cart_fastapi_health_and_auth_shape(cart_fastapi_module):
    client = TestClient(cart_fastapi_module.app)

    health_response = client.get("/api/v1/health")
    assert health_response.status_code == 200
    assert health_response.json()["status"] == "healthy"

    unauthorized_response = client.post("/api/v1/carts", json={})
    assert unauthorized_response.status_code == 401
    payload = unauthorized_response.json()
    assert payload["error"] == "UNAUTHORIZED"
    assert payload["message"] == "Autenticacion requerida"


def test_cart_fastapi_module_does_not_build_app_on_import(monkeypatch):
    monkeypatch.setenv("JWT_SECRET", "test-secret")
    monkeypatch.setenv("JWT_SECRET_KEY", "test-secret")
    monkeypatch.setenv("SHOPPING_AUTO_CREATE_SCHEMA", "false")

    module = _load_module("test_cart_fastapi_app_lazy_import", ROOT / "carrito" / "fastapi" / "app.py")

    assert module.app._app is None


def test_cart_fastapi_uses_configured_cors_origins(monkeypatch):
    monkeypatch.setenv("JWT_SECRET", "test-secret")
    monkeypatch.setenv("JWT_SECRET_KEY", "test-secret")
    monkeypatch.setenv("SHOPPING_AUTO_CREATE_SCHEMA", "false")
    monkeypatch.setenv("CORS_ORIGINS", "https://shop.example.com, https://admin.example.com")

    module = _load_module("test_cart_fastapi_app_configured_cors", ROOT / "carrito" / "fastapi" / "app.py")
    app = module.create_app()
    cors_middleware = next(middleware for middleware in app.user_middleware if middleware.cls.__name__ == "CORSMiddleware")

    assert cors_middleware.kwargs["allow_origins"] == [
        "https://shop.example.com",
        "https://admin.example.com",
    ]
