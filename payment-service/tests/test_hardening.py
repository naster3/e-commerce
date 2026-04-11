"""Hardening tests for payment-service."""

from __future__ import annotations

from pathlib import Path
from types import SimpleNamespace
from typing import cast

import pytest
import requests
from fastapi import FastAPI
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session
from shared.runtime import isolated_service_imports

ROOT = Path(__file__).resolve().parents[2]
SERVICE_ROOT = ROOT / "payment-service"

with isolated_service_imports(
    service_roots=(SERVICE_ROOT,),
    extra_sys_paths=(ROOT, SERVICE_ROOT),
):
    from app.config import settings
    from app.fastapi import dependencies as payment_dependencies
    from app.fastapi.app import create_app
    from app.fastapi.routers import health as health_routes
    from app.fastapi.routers import payments as payments_routes
    from app.fastapi.routers import webhooks as webhooks_routes
    from app.application.services.external_services import ExternalServices
    from app.application.services import payment_service as payment_service_module
    from app.application.services.payment_service import PaymentService
    from app.utils import auth as auth_module


class DummyDB:
    def add(self, _obj):
        return None

    def commit(self):
        return None

    def rollback(self):
        return None

    def close(self):
        return None


def _jwt_headers(extra: dict[str, str] | None = None) -> dict[str, str]:
    token = auth_module.generate_jwt("test-user", {"roles": ["customer"]})
    headers = {"Authorization": f"Bearer {token}"}
    if extra:
        headers.update(extra)
    return headers


@pytest.fixture
def auth_client(monkeypatch):
    monkeypatch.setattr(auth_module._auth.config, "api_key", "test-key")
    monkeypatch.setattr(auth_module._auth.config, "jwt_secret_key", "test-jwt-secret-key-with-min-32-bytes")
    monkeypatch.setattr(auth_module._auth.config, "jwt_algorithm", "HS256")
    monkeypatch.setattr(auth_module._auth.config, "environment", "production")
    monkeypatch.setattr(payment_dependencies.settings, "ENFORCE_IDEMPOTENCY", True)

    app = FastAPI()
    app.include_router(payments_routes.router)
    app.dependency_overrides[payment_dependencies.get_db] = lambda: DummyDB()
    app.dependency_overrides[payment_dependencies.require_auth] = (
        lambda: {"sub": "test-user", "roles": ["customer"]}
    )

    with TestClient(app) as client:
        yield client


def _valid_create_payload():
    return {
        "user_id": "user_1",
        "order_id": "order_1",
        "amount": 100.00,
        "currency": "USD",
        "gateway": "STRIPE",
        "customer_email": "test@example.com",
        "payment_method_token": "pm_card_visa",
    }


def test_create_requires_idempotency_key(auth_client):
    response = auth_client.post(
        "/api/payments/create",
        json=_valid_create_payload(),
        headers=_jwt_headers(),
    )
    assert response.status_code == 400
    body = response.json()
    assert body["error"] == "MISSING_IDEMPOTENCY_KEY"


def test_create_idempotency_replays_cached_response(auth_client, monkeypatch):
    store = {}

    def fake_find(_db, *, idempotency_key, method, path):
        return store.get((idempotency_key, method, path))

    def fake_save(
        _db,
        *,
        idempotency_key,
        method,
        path,
        request_hash_value,
        response_status,
        response_body,
    ):
        store[(idempotency_key, method, path)] = SimpleNamespace(
            request_hash=request_hash_value,
            response_status=response_status,
            response_body=response_body,
        )

    class FakePaymentService:
        calls = 0

        def __init__(self, _db):
            return None

        def create_payment(self, _request_data, _trace_id):
            FakePaymentService.calls += 1
            return SimpleNamespace(
                to_dict=lambda: {
                    "id": "pay_123",
                    "trace_id": "PAY-TRACE",
                    "status": "APPROVED",
                    "amount": 100.0,
                    "currency": "USD",
                }
            )

    monkeypatch.setattr(payment_dependencies, "find_idempotency_record", fake_find)
    monkeypatch.setattr(payment_dependencies, "save_idempotency_record", fake_save)
    monkeypatch.setattr(payments_routes, "PaymentService", FakePaymentService)

    headers = _jwt_headers({"Idempotency-Key": "idem-1"})
    payload = _valid_create_payload()

    first = auth_client.post("/api/payments/create", json=payload, headers=headers)
    second = auth_client.post("/api/payments/create", json=payload, headers=headers)

    assert first.status_code == 201
    assert second.status_code == 201
    assert FakePaymentService.calls == 1
    assert second.json()["id"] == "pay_123"


def test_confirm_idempotency_replays_cached_validation_error(auth_client, monkeypatch):
    store = {}

    def fake_find(_db, *, idempotency_key, method, path):
        return store.get((idempotency_key, method, path))

    def fake_save(
        _db,
        *,
        idempotency_key,
        method,
        path,
        request_hash_value,
        response_status,
        response_body,
    ):
        store[(idempotency_key, method, path)] = SimpleNamespace(
            request_hash=request_hash_value,
            response_status=response_status,
            response_body=response_body,
        )

    monkeypatch.setattr(payment_dependencies, "find_idempotency_record", fake_find)
    monkeypatch.setattr(payment_dependencies, "save_idempotency_record", fake_save)

    headers = _jwt_headers({"Idempotency-Key": "idem-confirm-validation"})
    payload = {"payment_id": "not-a-uuid"}

    first = auth_client.post("/api/payments/confirm", json=payload, headers=headers)
    second = auth_client.post("/api/payments/confirm", json=payload, headers=headers)

    assert first.status_code == 400
    assert second.status_code == 400
    assert first.json()["error"] == "VALIDATION_ERROR"
    assert second.json()["error"] == "VALIDATION_ERROR"


def test_confirm_idempotency_replays_cached_business_error(auth_client, monkeypatch):
    store = {}

    def fake_find(_db, *, idempotency_key, method, path):
        return store.get((idempotency_key, method, path))

    def fake_save(
        _db,
        *,
        idempotency_key,
        method,
        path,
        request_hash_value,
        response_status,
        response_body,
    ):
        store[(idempotency_key, method, path)] = SimpleNamespace(
            request_hash=request_hash_value,
            response_status=response_status,
            response_body=response_body,
        )

    class FakePaymentService:
        calls = 0

        def __init__(self, _db):
            return None

        def confirm_payment(self, *_args, **_kwargs):
            FakePaymentService.calls += 1
            raise ValueError("Pago no encontrado")

    monkeypatch.setattr(payment_dependencies, "find_idempotency_record", fake_find)
    monkeypatch.setattr(payment_dependencies, "save_idempotency_record", fake_save)
    monkeypatch.setattr(payments_routes, "PaymentService", FakePaymentService)

    headers = _jwt_headers({"Idempotency-Key": "idem-confirm-business"})
    payload = {"payment_id": "cd0d70a5-8fa6-414a-874b-92d4f3395a7c"}

    first = auth_client.post("/api/payments/confirm", json=payload, headers=headers)
    second = auth_client.post("/api/payments/confirm", json=payload, headers=headers)

    assert first.status_code == 404
    assert second.status_code == 404
    assert FakePaymentService.calls == 1


@pytest.mark.parametrize(
    ("path", "payload"),
    [
        ("/api/payments/refund", {"payment_id": "cd0d70a5-8fa6-414a-874b-92d4f3395a7c", "amount": 5.0}),
        ("/api/payments/cancel", {"payment_id": "cd0d70a5-8fa6-414a-874b-92d4f3395a7c", "reason": "duplicate"}),
    ],
)
def test_mutations_replay_cached_response_with_idempotency(auth_client, monkeypatch, path, payload):
    store = {}

    def fake_find(_db, *, idempotency_key, method, path):
        return store.get((idempotency_key, method, path))

    def fake_save(
        _db,
        *,
        idempotency_key,
        method,
        path,
        request_hash_value,
        response_status,
        response_body,
    ):
        store[(idempotency_key, method, path)] = SimpleNamespace(
            request_hash=request_hash_value,
            response_status=response_status,
            response_body=response_body,
        )

    class FakePaymentService:
        calls = 0

        def __init__(self, _db):
            return None

        def refund_payment(self, *_args, **_kwargs):
            FakePaymentService.calls += 1
            return SimpleNamespace(to_dict=lambda: {"id": "pay_123", "status": "REFUNDED"})

        def cancel_payment(self, *_args, **_kwargs):
            FakePaymentService.calls += 1
            return SimpleNamespace(to_dict=lambda: {"id": "pay_123", "status": "CANCELLED"})

    monkeypatch.setattr(payment_dependencies, "find_idempotency_record", fake_find)
    monkeypatch.setattr(payment_dependencies, "save_idempotency_record", fake_save)
    monkeypatch.setattr(payments_routes, "PaymentService", FakePaymentService)

    headers = _jwt_headers({"Idempotency-Key": "idem-mutation"})

    first = auth_client.post(path, json=payload, headers=headers)
    second = auth_client.post(path, json=payload, headers=headers)

    assert first.status_code == 200
    assert second.status_code == 200
    assert FakePaymentService.calls == 1


def test_user_payments_rejects_invalid_limit(auth_client):
    response = auth_client.get(
        "/api/payments/user/user_1?limit=abc",
        headers=_jwt_headers(),
    )
    assert response.status_code == 400
    body = response.json()
    assert body["error"] == "INVALID_PARAMETER"


def test_get_payment_by_id_success(auth_client, monkeypatch):
    payment_id = "cd0d70a5-8fa6-414a-874b-92d4f3395a7c"

    class FakePaymentService:
        def __init__(self, _db):
            return None

        def get_payment(self, requested_id):
            assert requested_id == payment_id
            return SimpleNamespace(
                to_dict=lambda: {
                    "id": payment_id,
                    "status": "APPROVED",
                    "amount": 99.99,
                    "currency": "USD",
                }
            )

    monkeypatch.setattr(payments_routes, "PaymentService", FakePaymentService)

    response = auth_client.get(
        f"/api/payments/{payment_id}",
        headers=_jwt_headers(),
    )

    assert response.status_code == 200
    body = response.json()
    assert body["id"] == payment_id
    assert body["status"] == "APPROVED"


def test_get_payment_rejects_invalid_uuid(auth_client):
    response = auth_client.get(
        "/api/payments/not-a-uuid",
        headers=_jwt_headers(),
    )

    assert response.status_code == 400
    body = response.json()
    assert body["error"] == "INVALID_UUID"


def test_health_does_not_leak_internal_error(monkeypatch):
    app = FastAPI()
    app.include_router(health_routes.router)

    class BrokenDB(DummyDB):
        def execute(self, *_args, **_kwargs):
            raise Exception("db password leaked")

    def broken_db():
        yield BrokenDB()

    monkeypatch.setattr(health_routes, "get_db", broken_db)

    with TestClient(app) as client:
        response = client.get("/health")

    assert response.status_code == 503
    body = response.json()
    assert body["error"] == "dependency_check_failed"


def test_notification_webhook_contract(monkeypatch):
    monkeypatch.setattr(settings, "NOTIFICATION_SERVICE_URL", "http://notification-service:8000")
    monkeypatch.setattr(settings, "NOTIFICATION_WEBHOOK_PATH", "/api/v1/webhooks/payments")
    monkeypatch.setattr(settings, "NOTIFICATION_WEBHOOK_API_KEY", "notif-key")

    captured = {}

    class DummyResponse:
        status_code = 202

    def fake_request(_self, method, url, json, headers, timeout):
        captured["method"] = method
        captured["url"] = url
        captured["json"] = json
        captured["headers"] = headers
        captured["timeout"] = timeout
        return DummyResponse()

    monkeypatch.setattr(requests.Session, "request", fake_request)

    service = ExternalServices()
    ok = service.send_payment_notification(
        payment_id="pay-1",
        user_id="user-1",
        order_id="order-1",
        status="APPROVED",
        amount=10.0,
        currency="USD",
        customer_email="u@example.com",
        trace_id="TRC-1",
    )

    assert ok is True
    assert captured["method"] == "POST"
    assert captured["url"].endswith("/api/v1/webhooks/payments")
    assert captured["headers"]["X-API-Key"] == "notif-key"
    assert captured["json"]["event_name"] == "payment.approved"


def test_payment_service_rolls_back_when_confirm_commit_fails(monkeypatch):
    class RollbackTrackingDB(DummyDB):
        def __init__(self):
            self.rolled_back = False

        def commit(self):
            raise RuntimeError("commit failed")

        def rollback(self):
            self.rolled_back = True

    payment = SimpleNamespace(
        id="pay-1",
        status="PENDING",
        gateway=SimpleNamespace(value="STRIPE"),
        gateway_payment_id="gw-1",
        trace_id="TRACE-1",
        error_code=None,
        error_message=None,
        processed_at=None,
    )
    gateway = SimpleNamespace(
        confirm_payment=lambda *_args, **_kwargs: SimpleNamespace(
            success=True,
            status="APPROVED",
            to_dict=lambda: {"status": "APPROVED"},
        )
    )

    monkeypatch.setattr(payment_service_module, "get_payment_or_raise", lambda _db, _payment_id: payment)
    monkeypatch.setattr(payment_service_module.GatewayFactory, "get_gateway", lambda _name: gateway)
    monkeypatch.setattr(payment_service_module, "create_payment_event", lambda *_args, **_kwargs: None)
    monkeypatch.setattr(payment_service_module, "notify_payment_approved", lambda *_args, **_kwargs: None)

    db = RollbackTrackingDB()
    service = PaymentService(db=cast(Session, db))

    with pytest.raises(RuntimeError, match="commit failed"):
        service.confirm_payment("pay-1")

    assert db.rolled_back is True


def test_external_services_retries_on_transient_timeout(monkeypatch):
    monkeypatch.setattr(settings, "USER_VALIDATION_ENABLED", True)
    monkeypatch.setattr(settings, "USER_VALIDATE_PATH", "/api/v1/users/{user_id}")
    monkeypatch.setattr(settings, "USER_SERVICE_URL", "http://user-service:5001")
    monkeypatch.setattr(settings, "HTTP_RETRY_ATTEMPTS", 3)
    monkeypatch.setattr(settings, "HTTP_RETRY_BASE_DELAY_SECONDS", 0)
    monkeypatch.setattr(settings, "HTTP_RETRY_MAX_DELAY_SECONDS", 0)
    monkeypatch.setattr(settings, "HTTP_CONNECT_TIMEOUT", 5.0)
    monkeypatch.setattr(settings, "HTTP_READ_TIMEOUT", 5.0)

    calls = {"count": 0}

    class DummyResponse:
        status_code = 200

        @staticmethod
        def json():
            return {"active": True}

    def fake_request(_self, **kwargs):
        calls["count"] += 1
        if calls["count"] == 1:
            raise requests.Timeout("timeout")
        return DummyResponse()

    monkeypatch.setattr(requests.Session, "request", fake_request)

    service = ExternalServices()
    assert service.validate_user("user-1", "TRACE-1") is True
    assert calls["count"] == 2


def test_external_services_reuse_shared_session():
    first = ExternalServices()
    second = ExternalServices()
    assert first.session is second.session


def test_webhook_duplicate_short_circuits(monkeypatch):
    app = FastAPI()
    app.include_router(webhooks_routes.router)

    def fake_db():
        yield DummyDB()

    gateway = SimpleNamespace(verify_webhook_signature=lambda *_args, **_kwargs: True)
    monkeypatch.setattr(webhooks_routes, "get_db", fake_db)
    monkeypatch.setattr(webhooks_routes.GatewayFactory, "get_gateway", lambda _name: gateway)
    monkeypatch.setattr(webhooks_routes, "_find_duplicate", lambda _db, **_kwargs: (True, None))

    with TestClient(app) as client:
        response = client.post(
            "/webhooks/stripe",
            json={"id": "evt_123", "type": "payment_intent.succeeded"},
            headers={"Stripe-Signature": "sig"},
        )

    assert response.status_code == 200
    assert response.json()["status"] == "duplicate"


def test_stripe_webhook_rejects_malformed_json(monkeypatch):
    app = FastAPI()
    app.include_router(webhooks_routes.router)

    def fake_db():
        yield DummyDB()

    gateway = SimpleNamespace(verify_webhook_signature=lambda *_args, **_kwargs: True)
    monkeypatch.setattr(webhooks_routes, "get_db", fake_db)
    monkeypatch.setattr(webhooks_routes.GatewayFactory, "get_gateway", lambda _name: gateway)

    with TestClient(app) as client:
        response = client.post(
            "/webhooks/stripe",
            data=b"{invalid-json",
            headers={"Stripe-Signature": "sig", "Content-Type": "application/json"},
        )

    assert response.status_code == 400
    assert response.json()["error"] == "Invalid JSON payload"


def test_azul_webhook_rejects_malformed_json(monkeypatch):
    app = FastAPI()
    app.include_router(webhooks_routes.router)

    def fake_db():
        yield DummyDB()

    gateway = SimpleNamespace(verify_webhook_signature=lambda *_args, **_kwargs: True)
    monkeypatch.setattr(webhooks_routes, "get_db", fake_db)
    monkeypatch.setattr(webhooks_routes.GatewayFactory, "get_gateway", lambda _name: gateway)

    with TestClient(app) as client:
        response = client.post(
            "/webhooks/azul",
            data=b"{invalid-json",
            headers={"X-Azul-Signature": "sig", "Content-Type": "application/json"},
        )

    assert response.status_code == 400
    assert response.json()["error"] == "Invalid JSON payload"


def test_payment_service_sanitizes_sensitive_event_fields():
    service = PaymentService(db=cast(Session, DummyDB()))
    result = service._sanitize_for_event(
        {
            "payment_method_token": "pm_secret",
            "nested": {"client_secret": "cs_secret", "ok": 1},
        }
    )
    assert result["payment_method_token"] == "***"
    assert result["nested"]["client_secret"] == "***"
    assert result["nested"]["ok"] == 1
