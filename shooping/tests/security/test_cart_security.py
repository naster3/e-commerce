"""Security-focused tests for cart API."""

from __future__ import annotations

import json
from uuid import uuid4

from domain.events import CartUpdated
from infrastructure.message_bus import message_bus


def test_protected_endpoints_require_auth(client):
    response = client.post(
        "/api/v1/carts",
        data=json.dumps({"currency": "DOP"}),
        content_type="application/json",
    )
    assert response.status_code == 401
    body = response.get_json()
    assert body["error"] == "UNAUTHORIZED"


def test_malformed_json_returns_400(client, auth_headers):
    response = client.post(
        "/api/v1/carts",
        data='{"currency":',
        content_type="application/json",
        headers=auth_headers,
    )
    assert response.status_code == 400
    body = response.get_json()
    assert body["code"] == "INVALID_INPUT"


def test_non_object_json_returns_400(client, auth_headers):
    response = client.post(
        "/api/v1/carts",
        data='["not-an-object"]',
        content_type="application/json",
        headers=auth_headers,
    )
    assert response.status_code == 400
    body = response.get_json()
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
        data=json.dumps({"currency": "USD"}),
        content_type="application/json",
        headers=auth_headers,
    )
    cart_id = create.get_json()["id"]

    add = client.post(
        f"/api/v1/carts/{cart_id}/items",
        data=json.dumps(
            {"sku": "SKU-USD-1", "name": "USD item", "qty": 1, "unit_price": "10.00"}
        ),
        content_type="application/json",
        headers=auth_headers,
    )
    assert add.status_code == 200
    body = add.get_json()
    assert body["currency"] == "USD"
    assert body["items"][0]["unit_price"]["currency"] == "USD"

