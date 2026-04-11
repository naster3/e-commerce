from __future__ import annotations

from fastapi.testclient import TestClient


def test_order_fastapi_status_catalog_requires_valid_auth(monkeypatch, order_fastapi_module):
    monkeypatch.setattr(order_fastapi_module.order_auth, "verify_jwt", lambda token: {"user_id": "u1", "roles": ["admin"]})

    client = TestClient(order_fastapi_module.app)
    response = client.get("/api/v1/orders/statuses", headers={"Authorization": "Bearer token"})

    assert response.status_code == 200
    payload = response.json()
    assert "statuses" in payload
    assert any(item["value"] == "CREATED" for item in payload["statuses"])
    assert response.headers["X-Service-Name"] == "order-service"


def test_order_fastapi_missing_idempotency_key_returns_400(monkeypatch, order_fastapi_module):
    monkeypatch.setattr(order_fastapi_module.order_auth, "verify_jwt", lambda token: {"user_id": "u1", "roles": ["admin"]})

    client = TestClient(order_fastapi_module.app)
    response = client.post(
        "/api/v1/orders",
        headers={"Authorization": "Bearer token"},
        json={"customer": {}, "items": []},
    )

    assert response.status_code == 400
    payload = response.json()
    assert payload["error"] == "MissingIdempotencyKey"


def test_order_fastapi_bootstraps_and_shuts_down_background_runtime(order_fastapi_module):
    runtime = order_fastapi_module.get_runtime()
    calls: list[tuple[str, object]] = []

    object.__setattr__(
        runtime,
        "bootstrap_background_workers",
        lambda logger=None: calls.append(("bootstrap", logger)) or {"started": True},
    )
    object.__setattr__(
        runtime,
        "shutdown_background_workers",
        lambda state, logger=None: calls.append(("shutdown", state)),
    )

    with TestClient(order_fastapi_module.create_app()) as client:
        response = client.get("/api/v1/health")
        assert response.status_code == 200

    assert calls[0][0] == "bootstrap"
    assert calls[1] == ("shutdown", {"started": True})
