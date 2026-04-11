from __future__ import annotations

import importlib

from fastapi.testclient import TestClient


def _load_catalog_module(monkeypatch):
    monkeypatch.setenv("SANITY_PROJECT_ID", "demo-project")
    monkeypatch.setenv("SANITY_TOKEN", "demo-token")
    monkeypatch.setenv("SANITY_DATASET", "production")
    monkeypatch.setenv("DEBUG", "false")

    import sanity_services.fastapi as catalog_app

    return importlib.reload(catalog_app)


def test_catalog_products_endpoint_preserves_envelope(monkeypatch):
    catalog_app = _load_catalog_module(monkeypatch)

    monkeypatch.setattr(
        catalog_app.product_service,
        "get_products",
        lambda filters: {
            "products": [{"_id": "prod-1", "name": "Runner"}],
            "total": 1,
        },
    )

    client = TestClient(catalog_app.create_app())
    response = client.get("/api/products/?category=running&limit=2")

    assert response.status_code == 200
    payload = response.json()
    assert payload["success"] is True
    assert payload["data"][0]["_id"] == "prod-1"
    assert payload["metadata"]["count"] == 1
    assert payload["metadata"]["filters_applied"]["category"] == "running"
    assert response.headers["X-Service-Name"] == "catalog-service"
    assert response.headers["X-Trace-ID"].startswith("TRC-")


def test_catalog_invalid_filters_return_400(monkeypatch):
    catalog_app = _load_catalog_module(monkeypatch)
    client = TestClient(catalog_app.create_app())

    response = client.get("/api/products/?min_price=-1")

    assert response.status_code == 400
    payload = response.json()
    assert payload["success"] is False
    assert "min_price" in payload["errors"]


def test_catalog_query_endpoint_is_disabled_when_debug_off(monkeypatch):
    catalog_app = _load_catalog_module(monkeypatch)
    client = TestClient(catalog_app.create_app())

    response = client.post("/api/products/query", json={"query": '*[_type == "product"]'})

    assert response.status_code == 403
    payload = response.json()
    assert payload["success"] is False
    assert payload["message"] == "Endpoint deshabilitado fuera de desarrollo"
