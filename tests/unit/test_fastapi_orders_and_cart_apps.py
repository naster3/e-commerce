from __future__ import annotations

import importlib.util
import os
import sys
from pathlib import Path

from fastapi.testclient import TestClient


ROOT = Path(__file__).resolve().parents[2]
LEGACY_NAMES = [
    "config",
    "api",
    "routes",
    "models",
    "extensions",
    "utils",
    "domain",
    "application",
    "infrastructure",
    "schemas",
    "services",
    "validators",
    "core",
]


def _purge_legacy_modules():
    for name in list(sys.modules.keys()):
        if any(name == item or name.startswith(f"{item}.") for item in LEGACY_NAMES):
            sys.modules.pop(name, None)


def _load_module(module_name: str, file_path: Path):
    _purge_legacy_modules()
    spec = importlib.util.spec_from_file_location(module_name, str(file_path))
    if spec is None or spec.loader is None:
        raise RuntimeError(f"Cannot load module from {file_path}")
    module = importlib.util.module_from_spec(spec)
    sys.modules[module_name] = module
    spec.loader.exec_module(module)
    return module


def test_order_fastapi_status_catalog_requires_valid_auth(monkeypatch):
    monkeypatch.setenv("JWT_SECRET", "test-secret")
    monkeypatch.setenv("JWT_SECRET_KEY", "test-secret")

    module = _load_module("test_order_fastapi_app", ROOT / "order-service" / "fastapi" / "app.py")
    monkeypatch.setattr(module.order_auth, "verify_jwt", lambda token: {"user_id": "u1", "roles": ["admin"]})

    client = TestClient(module.create_app())
    response = client.get("/api/v1/orders/statuses", headers={"Authorization": "Bearer token"})

    assert response.status_code == 200
    payload = response.json()
    assert "statuses" in payload
    assert any(item["value"] == "CREATED" for item in payload["statuses"])
    assert response.headers["X-Service-Name"] == "order-service"


def test_order_fastapi_missing_idempotency_key_returns_400(monkeypatch):
    monkeypatch.setenv("JWT_SECRET", "test-secret")
    monkeypatch.setenv("JWT_SECRET_KEY", "test-secret")

    module = _load_module("test_order_fastapi_app_missing_key", ROOT / "order-service" / "fastapi" / "app.py")
    monkeypatch.setattr(module.order_auth, "verify_jwt", lambda token: {"user_id": "u1", "roles": ["admin"]})

    client = TestClient(module.create_app())
    response = client.post(
        "/api/v1/orders",
        headers={"Authorization": "Bearer token"},
        json={"customer": {}, "items": []},
    )

    assert response.status_code == 400
    payload = response.json()
    assert payload["error"] == "MissingIdempotencyKey"


def test_cart_fastapi_health_and_auth_shape(monkeypatch):
    monkeypatch.setenv("JWT_SECRET", "test-secret")
    monkeypatch.setenv("JWT_SECRET_KEY", "test-secret")
    monkeypatch.setenv("SHOPPING_AUTO_CREATE_SCHEMA", "false")

    module = _load_module("test_cart_fastapi_app", ROOT / "shooping" / "fastapi" / "app.py")

    client = TestClient(module.create_app())

    health_response = client.get("/api/v1/health")
    assert health_response.status_code == 200
    assert health_response.json()["status"] == "healthy"

    unauthorized_response = client.post("/api/v1/carts", json={})
    assert unauthorized_response.status_code == 401
    payload = unauthorized_response.json()
    assert payload["error"] == "UNAUTHORIZED"
    assert payload["message"] == "Autenticacion requerida"


def test_notification_fastapi_root_and_unauthorized_shape(monkeypatch):
    monkeypatch.setenv("JWT_SECRET", "test-secret")
    monkeypatch.setenv("JWT_SECRET_KEY", "test-secret")

    module = _load_module("test_notification_fastapi_app", ROOT / "notification-service" / "fastapi" / "app.py")
    client = TestClient(module.create_app())

    root_response = client.get("/")
    assert root_response.status_code == 200
    assert root_response.json()["service"] == "Notification Service"

    unauthorized_response = client.get("/api/v1/notifications")
    assert unauthorized_response.status_code == 401
    payload = unauthorized_response.json()
    assert payload["error"] == "UNAUTHORIZED"
