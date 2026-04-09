from __future__ import annotations

import importlib.util
import types
import sys
from pathlib import Path

from fastapi.testclient import TestClient


ROOT = Path(__file__).resolve().parents[2]


def _load_module(module_name: str, file_path: Path):
    spec = importlib.util.spec_from_file_location(module_name, str(file_path))
    if spec is None or spec.loader is None:
        raise RuntimeError(f"Cannot load module from {file_path}")
    module = importlib.util.module_from_spec(spec)
    sys.modules[module_name] = module
    spec.loader.exec_module(module)
    return module


def test_payment_fastapi_health_and_missing_idempotency(monkeypatch):
    monkeypatch.setenv("ENVIRONMENT", "testing")
    monkeypatch.setenv("JWT_SECRET_KEY", "test-jwt-secret-key-with-min-32-bytes")
    monkeypatch.setenv("SECRET_KEY", "test-secret-key-with-min-32-bytes")
    monkeypatch.setenv(
        "DATABASE_URL",
        f"sqlite:///{(ROOT / '.runtime' / 'data' / 'payment_fastapi_test.db').as_posix()}",
    )
    module = _load_module("test_payment_entrypoint", ROOT / "payment-service" / "entrypoint.py")
    monkeypatch.setattr(module.payment_dependencies.payment_auth, "verify_jwt", lambda token: {"user_id": "u1"})

    client = TestClient(module.create_app())

    health_response = client.get("/health")
    assert health_response.status_code in (200, 503)

    create_response = client.post(
        "/api/payments/create",
        headers={"Authorization": "Bearer token"},
        json={
            "user_id": "user_1",
            "order_id": "order_1",
            "amount": 10,
            "currency": "USD",
            "gateway": "STRIPE",
        },
    )
    assert create_response.status_code == 400
    payload = create_response.json()
    assert payload["error"] == "MISSING_IDEMPOTENCY_KEY"


def test_payment_fastapi_import_restores_preloaded_app_alias(monkeypatch):
    monkeypatch.setenv("ENVIRONMENT", "testing")
    monkeypatch.setenv("JWT_SECRET_KEY", "test-jwt-secret-key-with-min-32-bytes")
    monkeypatch.setenv("SECRET_KEY", "test-secret-key-with-min-32-bytes")

    preloaded_app = types.ModuleType("app")
    preloaded_app.__file__ = str(ROOT / "external-app.py")
    monkeypatch.setitem(sys.modules, "app", preloaded_app)

    module = _load_module("test_payment_entrypoint_isolated", ROOT / "payment-service" / "entrypoint.py")

    assert module.app is not None
    assert sys.modules.get("app") is preloaded_app
