"""API hardening tests for order-service."""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path
from types import SimpleNamespace

import pytest
from fastapi.testclient import TestClient

ROOT_DIR = Path(__file__).resolve().parents[2]
SERVICE_ROOT = ROOT_DIR / "order-service"

def _prioritize_path(path: Path) -> None:
    path_str = str(path)
    if path_str in sys.path:
        sys.path.remove(path_str)
    sys.path.insert(0, path_str)


_prioritize_path(ROOT_DIR)
_prioritize_path(SERVICE_ROOT)

for name in list(sys.modules.keys()):
    if not any(name == alias or name.startswith(f"{alias}.") for alias in ("infrastructure", "api", "config", "application", "domain")):
        continue
    module = sys.modules.get(name)
    module_file = getattr(module, "__file__", "") if module is not None else ""
    if module_file and str(SERVICE_ROOT) not in module_file:
        sys.modules.pop(name, None)

from infrastructure import auth as auth_module


def _load_order_wrapper_module():
    module_name = "test_order_service_app_module"
    sys.modules.pop(module_name, None)
    sys.modules.pop("order_service_fastapi_app_module", None)
    spec = importlib.util.spec_from_file_location(module_name, SERVICE_ROOT / "app.py")
    if spec is None or spec.loader is None:
        raise RuntimeError("Cannot load order app module")
    module = importlib.util.module_from_spec(spec)
    sys.modules[module_name] = module
    spec.loader.exec_module(module)
    return module


class DummySession:
    def close(self):
        return None

    def rollback(self):
        return None

    def commit(self):
        return None


class DummyListResponse:
    def __init__(self, total=0):
        self.total = total

    def model_dump(self):
        return {
            "orders": [],
            "total": self.total,
            "page": 1,
            "pageSize": 20,
            "totalPages": 0,
        }


class FakeIdempotency:
    def __init__(self, checker=None):
        self._checker = checker or (lambda *args, **kwargs: None)

    def check_idempotency_key(self, *args, **kwargs):
        return self._checker(*args, **kwargs)

    def save_response(self, *args, **kwargs):
        return None


class FakeUoW:
    def __init__(self, _db, checker=None):
        self.idempotency = FakeIdempotency(checker=checker)

    def commit(self):
        return None


def _override_runtime_attr(app_module, name: str, value) -> None:
    object.__setattr__(app_module.get_runtime(), name, value)


def _jwt_headers(
    extra: dict[str, str] | None = None,
    *,
    roles: list[str] | None = None,
) -> dict[str, str]:
    active_auth_module = sys.modules.get("infrastructure.auth", auth_module)
    claims = {"roles": roles} if roles is not None else None
    token = active_auth_module.generate_jwt("test-user", claims)
    headers = {"Authorization": f"Bearer {token}"}
    if extra:
        headers.update(extra)
    return headers


@pytest.fixture
def app_module():
    wrapper_module = _load_order_wrapper_module()
    wrapper_module.create_app()
    return sys.modules["order_service_fastapi_app_module"]


@pytest.fixture
def client(monkeypatch, app_module):
    wrapper_module = sys.modules["test_order_service_app_module"]
    app = wrapper_module.create_app()
    monkeypatch.setattr(auth_module._auth.config, "api_key", "test-key")
    monkeypatch.setattr(auth_module._auth.config, "environment", "production")
    monkeypatch.setattr(app_module, "create_session", lambda: DummySession())

    with TestClient(app) as test_client:
        yield test_client


def test_orders_list_requires_auth(client):
    response = client.get("/api/v1/orders")
    assert response.status_code == 401


def test_orders_list_allows_valid_jwt(client, monkeypatch, app_module):
    monkeypatch.setattr(
        app_module,
        "get_order_service",
        lambda: SimpleNamespace(list_orders=lambda *args, **kwargs: DummyListResponse(total=0)),
    )

    response = client.get("/api/v1/orders", headers=_jwt_headers())
    assert response.status_code == 200


def test_orders_list_rejects_invalid_page(client, monkeypatch, app_module):
    monkeypatch.setattr(
        app_module,
        "get_order_service",
        lambda: SimpleNamespace(list_orders=lambda *args, **kwargs: DummyListResponse(total=0)),
    )

    response = client.get("/api/v1/orders?page=abc", headers=_jwt_headers())
    assert response.status_code == 400
    assert response.json()["error"] == "InvalidParameter"


def test_orders_list_rejects_invalid_page_size(client, monkeypatch, app_module):
    monkeypatch.setattr(
        app_module,
        "get_order_service",
        lambda: SimpleNamespace(list_orders=lambda *args, **kwargs: DummyListResponse(total=0)),
    )

    response = client.get("/api/v1/orders?page_size=1000", headers=_jwt_headers())
    assert response.status_code == 400
    assert response.json()["error"] == "InvalidParameter"


def test_statuses_public_catalog_excludes_internal_state(client):
    response = client.get("/api/v1/orders/statuses", headers=_jwt_headers())
    assert response.status_code == 200

    statuses = response.json()["statuses"]
    values = {item["value"] for item in statuses}
    assert "DELIVERED" not in values
    assert all(item["internal"] is False for item in statuses)


def test_statuses_internal_requires_role_token(client):
    response = client.get("/api/v1/orders/statuses/internal")
    assert response.status_code == 401
    assert response.json()["error"] == "UNAUTHORIZED"


def test_statuses_internal_rejects_jwt_without_required_role(client):
    active_auth_module = sys.modules.get("infrastructure.auth", auth_module)
    token = active_auth_module.generate_jwt("user-1", {"roles": ["customer"]})
    response = client.get(
        "/api/v1/orders/statuses/internal",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert response.status_code == 403
    assert response.json()["error"] == "FORBIDDEN"


def test_statuses_internal_catalog_includes_delivered_for_admin_role(client):
    active_auth_module = sys.modules.get("infrastructure.auth", auth_module)
    token = active_auth_module.generate_jwt("admin-1", {"roles": ["admin"]})
    response = client.get(
        "/api/v1/orders/statuses/internal",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert response.status_code == 200

    statuses = response.json()["statuses"]
    delivered = next(item for item in statuses if item["value"] == "DELIVERED")
    assert delivered["internal"] is True
    assert "DELIVERED" in {item["value"] for item in statuses}


def test_orders_list_rejects_internal_status_filter(client, monkeypatch, app_module):
    monkeypatch.setattr(
        app_module,
        "get_order_service",
        lambda: SimpleNamespace(list_orders=lambda *args, **kwargs: DummyListResponse(total=0)),
    )
    response = client.get(
        "/api/v1/orders?status=DELIVERED",
        headers=_jwt_headers(),
    )
    assert response.status_code == 400
    body = response.json()
    assert body["error"] == "InvalidParameter"
    assert "DELIVERED" not in body["valid_statuses"]


def test_create_order_rejects_invalid_json(client, monkeypatch, app_module):
    _override_runtime_attr(app_module, "create_uow", lambda db: FakeUoW(db))

    response = client.post(
        "/api/v1/orders",
        content="{",
        headers={**_jwt_headers({"Idempotency-Key": "idem-create-1"}), "Content-Type": "application/json"},
    )
    assert response.status_code == 400
    assert response.json()["error"] == "InvalidJSON"


def test_create_order_sanitizes_internal_errors(client, monkeypatch, app_module):
    _override_runtime_attr(app_module, "create_uow", lambda db: FakeUoW(db))
    _override_runtime_attr(
        app_module,
        "get_order_service",
        lambda: SimpleNamespace(
            create_order=lambda *args, **kwargs: (_ for _ in ()).throw(Exception("db password leaked"))
        ),
    )

    response = client.post(
        "/api/v1/orders",
        json={
            "customer": {"email": "test@example.com", "name": "John"},
            "items": [{"sku": "SKU1", "name": "Item", "quantity": 1, "unitPrice": 10}],
            "shippingAddress": {
                "street": "Street",
                "city": "City",
                "state": "ST",
                "zipCode": "12345",
                "country": "US",
            },
            "billingAddress": {
                "street": "Street",
                "city": "City",
                "state": "ST",
                "zipCode": "12345",
                "country": "US",
            },
            "paymentMethod": "card",
        },
        headers=_jwt_headers({"Idempotency-Key": "idem-create-2"}),
    )

    assert response.status_code == 500
    body = response.json()
    assert body["message"] == "No fue posible crear la orden"
    assert "password" not in body["message"].lower()


def test_ship_requires_idempotency_key(client):
    response = client.post("/api/v1/orders/ord_123/ship", headers=_jwt_headers())
    assert response.status_code == 400
    assert response.json()["error"] == "MissingIdempotencyKey"


def test_cancel_requires_idempotency_key(client):
    response = client.post("/api/v1/orders/ord_123/cancel", headers=_jwt_headers())
    assert response.status_code == 400
    assert response.json()["error"] == "MissingIdempotencyKey"


def test_pay_returns_409_on_idempotency_conflict(client, monkeypatch, app_module):
    checker = lambda *args, **kwargs: (_ for _ in ()).throw(
        ValueError("La clave de idempotencia ya fue usada")
    )
    _override_runtime_attr(app_module, "create_uow", lambda db: FakeUoW(db, checker=checker))

    response = client.post(
        "/api/v1/orders/ord_123/pay",
        headers=_jwt_headers({"Idempotency-Key": "idem-pay-1"}),
    )

    assert response.status_code == 409
    assert response.json()["error"] == "IdempotencyConflict"


def test_pay_returns_500_on_unexpected_internal_error(client, monkeypatch, app_module):
    _override_runtime_attr(app_module, "create_uow", lambda db: FakeUoW(db))
    _override_runtime_attr(
        app_module,
        "get_order_service",
        lambda: SimpleNamespace(pay_order=lambda *args, **kwargs: (_ for _ in ()).throw(Exception("gateway timeout"))),
    )

    response = client.post(
        "/api/v1/orders/ord_123/pay",
        headers=_jwt_headers({"Idempotency-Key": "idem-pay-2"}),
    )

    assert response.status_code == 500
    assert response.json()["error"] == "PaymentError"


def test_cancel_returns_409_on_domain_conflict(client, monkeypatch, app_module):
    domain_exceptions_module = sys.modules["domain.exceptions"]
    invalid_transition = domain_exceptions_module.InvalidOrderStateTransition
    _override_runtime_attr(app_module, "create_uow", lambda db: FakeUoW(db))
    _override_runtime_attr(
        app_module,
        "get_order_service",
        lambda: SimpleNamespace(
            cancel_order=lambda *args, **kwargs: (_ for _ in ()).throw(
                invalid_transition(
                    SimpleNamespace(value="PAID"),
                    SimpleNamespace(value="CANCELLED"),
                )
            )
        ),
    )

    response = client.post(
        "/api/v1/orders/ord_123/cancel",
        headers=_jwt_headers({"Idempotency-Key": "idem-cancel-1"}),
        json={},
    )

    assert response.status_code == 409
    assert response.json()["error"] == "CancellationConflict"
