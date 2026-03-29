"""Security-focused tests for cart API."""

from __future__ import annotations

from uuid import uuid4

from shooping.domain.events import CartUpdated
from shooping.infrastructure.message_bus import message_bus


def test_protected_endpoints_require_auth(client):
    response = client.post(
        "/api/v1/carts",
        json={"currency": "DOP"},
    )
    assert response.status_code == 401
    body = response.json()
    assert body["error"] == "UNAUTHORIZED"


def test_malformed_json_returns_400(client, auth_headers):
    response = client.post(
        "/api/v1/carts",
        content='{"currency":',
        headers={"Content-Type": "application/json", **auth_headers},
    )
    assert response.status_code == 400
    body = response.json()
    assert body["code"] == "INVALID_INPUT"


def test_non_object_json_returns_400(client, auth_headers):
    response = client.post(
        "/api/v1/carts",
        content='["not-an-object"]',
        headers={"Content-Type": "application/json", **auth_headers},
    )
    assert response.status_code == 400
    body = response.json()
    assert body["code"] == "INVALID_INPUT"


def test_message_bus_handlers_no_import_error(caplog):
    caplog.set_level("ERROR")
    event = CartUpdated(cart_id=uuid4(), user_id="user-1", action="item_added", details={})
    message_bus.publish(event)
    logs = "\n".join(record.message for record in caplog.records)
    assert "attempted relative import beyond top-level package" not in logs


def test_add_item_uses_cart_currency(client, auth_headers):
    create = client.post(
        "/api/v1/carts",
        json={"currency": "USD"},
        headers=auth_headers,
    )
    cart_id = create.json()["id"]

    add = client.post(
        f"/api/v1/carts/{cart_id}/items",
        json={"sku": "SKU-USD-1", "name": "USD item", "qty": 1, "unit_price": "10.00"},
        headers=auth_headers,
    )
    assert add.status_code == 200
    body = add.json()
    assert body["currency"] == "USD"
    assert body["items"][0]["unit_price"]["currency"] == "USD"
