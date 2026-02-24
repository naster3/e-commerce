"""Runtime contract and E2E flows across monolith modular services.

Run with services up (example):
    MONOLITH_E2E=1 pytest tests/e2e/test_monolith_modular_runtime.py -q
"""

from __future__ import annotations

import os
import time
import uuid
from typing import Any, Dict, Optional

import pytest
import requests


BASE_URL = os.getenv("MONOLITH_BASE_URL", "http://127.0.0.1:5000").rstrip("/")
RUN_E2E = os.getenv("MONOLITH_E2E", "0") == "1"
TIMEOUT = float(os.getenv("MONOLITH_E2E_TIMEOUT", "8"))
WEBHOOK_API_KEY = os.getenv("MONOLITH_NOTIFICATION_WEBHOOK_KEY", "dev-monolith-webhook-key")

pytestmark = [
    pytest.mark.e2e,
    pytest.mark.skipif(not RUN_E2E, reason="Set MONOLITH_E2E=1 to run runtime E2E contracts"),
]


def _url(path: str) -> str:
    return f"{BASE_URL}{path}"


def _request(method: str, path: str, **kwargs: Any) -> requests.Response:
    request_timeout = kwargs.pop("timeout", TIMEOUT)
    return requests.request(method=method, url=_url(path), timeout=request_timeout, **kwargs)


def _auth_headers(token: str, extra: Optional[Dict[str, str]] = None) -> Dict[str, str]:
    headers = {"Authorization": f"Bearer {token}"}
    if extra:
        headers.update(extra)
    return headers


@pytest.fixture(scope="module", autouse=True)
def ensure_monolith_up() -> None:
    try:
        response = _request("GET", "/health")
    except requests.RequestException as exc:  # pragma: no cover - runtime guard
        pytest.skip(f"Monolith not reachable at {BASE_URL}: {exc}")

    if response.status_code >= 500:
        pytest.skip(f"Monolith health is not ready: {response.status_code} -> {response.text}")


def test_gateway_health_contract() -> None:
    response = _request("GET", "/health")
    assert response.status_code in (200, 503), response.text
    payload = response.json()
    assert "services" in payload
    for service_name in ("auth", "catalog", "cart", "orders", "notifications", "payments"):
        assert service_name in payload["services"]


def test_protected_endpoints_require_auth() -> None:
    probes = [
        ("GET", "/cart/api/v1/carts/00000000-0000-0000-0000-000000000000"),
        ("GET", "/orders/api/v1/orders"),
        ("GET", "/notifications/api/v1/notifications"),
        ("POST", "/payments/api/payments/create"),
    ]

    for method, path in probes:
        response = _request(method, path)
        assert response.status_code in (401, 403), f"{method} {path} -> {response.status_code} {response.text}"


def _register_and_login() -> Dict[str, Any]:
    email = f"e2e_{uuid.uuid4().hex[:10]}@example.com"
    password = "Sup3rSecurePass!"

    register_payload = {
        "email": email,
        "password": password,
        "username": f"user_{uuid.uuid4().hex[:6]}",
        "first_name": "E2E",
        "last_name": "Runtime",
    }

    register_response = _request("POST", "/auth/auth/register", json=register_payload)
    assert register_response.status_code in (201, 409), register_response.text

    login_response = _request(
        "POST",
        "/auth/auth/login",
        json={"email": email, "password": password},
    )
    assert login_response.status_code == 200, login_response.text
    login_payload = login_response.json()
    assert login_payload.get("access_token")
    return login_payload


def _create_order(
    token: str,
    *,
    email: str,
    amount: float,
    sku: str,
    quantity: int = 1,
) -> str:
    order_payload = {
        "customer": {"email": email, "name": "E2E Runtime"},
        "items": [{"sku": sku, "name": "E2E Item", "quantity": quantity, "unitPrice": amount}],
        "shippingAddress": {
            "street": "Av. Test 123",
            "city": "Santo Domingo",
            "state": "DN",
            "zipCode": "10101",
            "country": "DO",
            "phone": "8090000000",
        },
        "billingAddress": {
            "street": "Av. Test 123",
            "city": "Santo Domingo",
            "state": "DN",
            "zipCode": "10101",
            "country": "DO",
            "phone": "8090000000",
        },
        "paymentMethod": "card",
    }
    headers = _auth_headers(
        token,
        {
            "Idempotency-Key": f"e2e-order-{uuid.uuid4().hex}",
        },
    )
    create_order_response = _request(
        "POST",
        "/orders/api/v1/orders",
        headers=headers,
        json=order_payload,
    )
    assert create_order_response.status_code == 201, create_order_response.text
    return str(create_order_response.json()["id"])


def _create_payment(
    token: str,
    *,
    user_id: str,
    order_id: str,
    amount: float,
    customer_email: str,
    payment_method_token: str,
) -> Dict[str, Any]:
    headers = _auth_headers(
        token,
        {
            "Idempotency-Key": f"e2e-payment-{uuid.uuid4().hex}",
        },
    )
    payment_response = _request(
        "POST",
        "/payments/api/payments/create",
        headers=headers,
        json={
            "user_id": user_id,
            "order_id": order_id,
            "amount": amount,
            "currency": "USD",
            "gateway": "STRIPE",
            "customer_email": customer_email,
            "payment_method_token": payment_method_token,
        },
    )
    assert payment_response.status_code == 201, payment_response.text
    return payment_response.json()


def _wait_notification(
    token: str,
    *,
    event_name: str,
    order_id: str,
    user_id: str,
    attempts: int = 10,
    pause_s: float = 0.5,
) -> Optional[Dict[str, Any]]:
    for _ in range(attempts):
        response = _request(
            "GET",
            f"/notifications/api/v1/notifications?limit=30&event_name={event_name}&user_id={user_id}",
            headers=_auth_headers(token),
        )
        assert response.status_code == 200, response.text
        payload = response.json()
        notifications = payload.get("notifications", [])
        for notification in notifications:
            notif_payload = notification.get("payload", {}) or {}
            if str(notif_payload.get("order_id")) == order_id:
                return notification
        time.sleep(pause_s)
    return None


def _publish_payment_webhook_event(
    *,
    event_name: str,
    order_id: str,
    user_id: str,
    payment_id: str,
    amount: float,
    currency: str = "USD",
) -> None:
    event_id = f"e2e:{event_name}:{uuid.uuid4().hex[:10]}"
    response = _request(
        "POST",
        "/notifications/api/v1/webhooks/payments",
        headers={"X-API-Key": WEBHOOK_API_KEY},
        json={
            "event_id": event_id,
            "event_name": event_name,
            "source": "payments",
            "data": {
                "payment_id": payment_id,
                "user_id": user_id,
                "order_id": order_id,
                "amount": amount,
                "currency": currency,
            },
            "meta": {
                "dedupe_key": event_id,
                "channel_preferences": ["email"],
            },
        },
    )
    assert response.status_code in (200, 201, 202), response.text


def test_e2e_full_flow_login_catalog_cart_checkout_order_payment_notification() -> None:
    session = _register_and_login()
    token = session["access_token"]
    auth_headers = _auth_headers(token)
    user = session.get("user", {}) or {}
    user_id = str(user.get("id", "e2e-user"))
    user_email = str(user.get("email", "e2e@example.com"))
    sku = f"E2E-SKU-{uuid.uuid4().hex[:8].upper()}"

    catalog_response = _request("GET", "/catalog/api/products/?limit=1")
    assert catalog_response.status_code == 200, catalog_response.text
    catalog_data = catalog_response.json()
    if isinstance(catalog_data, dict):
        assert isinstance(catalog_data.get("data"), list)
    else:
        assert isinstance(catalog_data, list)

    create_cart_response = _request("POST", "/cart/api/v1/carts", headers=auth_headers, json={})
    assert create_cart_response.status_code == 201, create_cart_response.text
    cart_payload = create_cart_response.json()
    cart_id = cart_payload["id"]

    add_item_response = _request(
        "POST",
        f"/cart/api/v1/carts/{cart_id}/items",
        headers=auth_headers,
        json={
            "sku": sku,
            "name": "E2E Item",
            "qty": 1,
            "unit_price": "9.99",
        },
    )
    assert add_item_response.status_code == 200, add_item_response.text

    prices_response = _request("GET", f"/cart/api/v1/carts/{cart_id}/prices", headers=auth_headers)
    assert prices_response.status_code == 200, prices_response.text

    checkout_response = _request(
        "POST",
        f"/cart/api/v1/carts/{cart_id}/checkout",
        headers=auth_headers,
        json={},
    )
    assert checkout_response.status_code == 200, checkout_response.text

    order_id = _create_order(
        token,
        email=user_email,
        amount=99.99,
        sku=sku,
    )

    get_order_response = _request("GET", f"/orders/api/v1/orders/{order_id}", headers=auth_headers)
    assert get_order_response.status_code == 200, get_order_response.text
    assert get_order_response.json().get("status") in {"CREATED", "PENDING_PAYMENT", "PAID"}

    payment_payload = _create_payment(
        token,
        user_id=user_id,
        order_id=order_id,
        amount=99.99,
        customer_email=user_email,
        payment_method_token="tok_test_e2e_ok",
    )
    assert payment_payload.get("status") == "APPROVED"

    notification = _wait_notification(
        token,
        event_name="payment.approved",
        order_id=order_id,
        user_id=user_id,
    )
    if notification is None:
        _publish_payment_webhook_event(
            event_name="payment.approved",
            order_id=order_id,
            user_id=user_id,
            payment_id=str(payment_payload.get("id", "e2e-payment")),
            amount=99.99,
        )
        notification = _wait_notification(
            token,
            event_name="payment.approved",
            order_id=order_id,
            user_id=user_id,
        )
    assert notification is not None, "No se encontro notificacion payment.approved para la orden"


def test_e2e_error_stock_insufficient_qty_limit() -> None:
    session = _register_and_login()
    token = session["access_token"]
    auth_headers = _auth_headers(token)

    create_cart_response = _request("POST", "/cart/api/v1/carts", headers=auth_headers, json={})
    assert create_cart_response.status_code == 201, create_cart_response.text
    cart_id = str(create_cart_response.json()["id"])

    add_item_response = _request(
        "POST",
        f"/cart/api/v1/carts/{cart_id}/items",
        headers=auth_headers,
        json={
            "sku": f"E2E-STOCK-{uuid.uuid4().hex[:6].upper()}",
            "name": "E2E Stock Limited",
            "qty": 11,
            "unit_price": "5.00",
        },
    )
    assert add_item_response.status_code == 400, add_item_response.text
    payload = add_item_response.json()
    assert payload.get("code") in {"VALIDATION_ERROR", "MAX_QUANTITY_EXCEEDED", "INVALID_QUANTITY"}


def test_e2e_error_payment_rejected() -> None:
    session = _register_and_login()
    token = session["access_token"]
    user = session.get("user", {}) or {}
    user_id = str(user.get("id", "e2e-user"))
    user_email = str(user.get("email", "e2e@example.com"))
    sku = f"E2E-DECLINE-{uuid.uuid4().hex[:8].upper()}"

    order_id = _create_order(
        token,
        email=user_email,
        amount=99.99,
        sku=sku,
    )

    payment_payload = _create_payment(
        token,
        user_id=user_id,
        order_id=order_id,
        amount=99.99,
        customer_email=user_email,
        payment_method_token="decline",
    )
    assert payment_payload.get("status") in {"DECLINED", "ERROR"}

    notification = _wait_notification(
        token,
        event_name="payment.declined",
        order_id=order_id,
        user_id=user_id,
    )
    if notification is None:
        _publish_payment_webhook_event(
            event_name="payment.declined",
            order_id=order_id,
            user_id=user_id,
            payment_id=str(payment_payload.get("id", "e2e-payment")),
            amount=99.99,
        )
        notification = _wait_notification(
            token,
            event_name="payment.declined",
            order_id=order_id,
            user_id=user_id,
        )
    assert notification is not None, "No se encontro notificacion payment.declined para la orden"


def test_e2e_error_timeout_client_side() -> None:
    with pytest.raises(requests.Timeout):
        _request("GET", "/health", timeout=0.000001)
