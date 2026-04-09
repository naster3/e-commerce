"""Smoke and security tests for sanity_services API."""

from __future__ import annotations

import sys
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

ROOT_DIR = Path(__file__).resolve().parents[2]
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from sanity_services import fastapi as catalog_fastapi_app


@pytest.fixture
def client(monkeypatch):
    """Build app client with external Sanity calls stubbed."""

    def fake_get_products(_filters):
        return {
            "products": [
                {
                    "_id": "product-1",
                    "name": "Runner Pro",
                    "price": 100,
                }
            ],
            "total": 1,
        }

    monkeypatch.setattr(catalog_fastapi_app.product_service, "get_products", fake_get_products)
    monkeypatch.setattr(
        catalog_fastapi_app.product_service,
        "get_product_by_id",
        lambda _product_id: {"_id": "product-1", "name": "Runner Pro"},
    )
    monkeypatch.setattr(
        catalog_fastapi_app.product_service,
        "search_products",
        lambda _term: [{"_id": "product-1", "name": "Runner Pro"}],
    )
    monkeypatch.setattr(
        catalog_fastapi_app.product_service,
        "get_categories",
        lambda: ["Hombre", "Mujer"],
    )
    monkeypatch.setattr(
        catalog_fastapi_app.product_service,
        "get_featured_products",
        lambda _limit: [{"_id": "product-1", "name": "Runner Pro"}],
    )
    monkeypatch.setattr(
        catalog_fastapi_app.product_service,
        "get_products_on_sale",
        lambda _limit: [{"_id": "product-2", "name": "Trail Max"}],
    )
    monkeypatch.setattr(
        catalog_fastapi_app.product_service,
        "get_related_products",
        lambda _product_id, _limit: [{"_id": "product-3", "name": "Daily Slip"}],
    )
    monkeypatch.setattr(
        catalog_fastapi_app.product_service,
        "get_product_stats",
        lambda: {"total_products": 3},
    )

    app = catalog_fastapi_app.create_app()
    with TestClient(app) as test_client:
        yield test_client


def test_root_and_health_ok(client):
    root = client.get("/")
    health = client.get("/health")

    assert root.status_code == 200
    assert health.status_code == 200


def test_products_smoke_ok(client):
    response = client.get("/api/products/")
    body = response.json()

    assert response.status_code == 200
    assert body["success"] is True
    assert isinstance(body["data"], list)
    assert body["metadata"]["count"] == 1


def test_search_short_term_rejected(client):
    response = client.get("/api/products/search?q=a")
    body = response.json()

    assert response.status_code == 400
    assert body["success"] is False
    assert "errors" in body


def test_negative_limit_rejected(client):
    response = client.get("/api/products/?limit=-1")
    body = response.json()

    assert response.status_code == 400
    assert body["success"] is False
    assert "limit" in body["errors"]


def test_internal_error_not_leaked(client, monkeypatch):
    def explode(_filters):
        raise RuntimeError("db password leaked")

    monkeypatch.setattr(catalog_fastapi_app.product_service, "get_products", explode)

    response = client.get("/api/products/")
    body = response.json()
    text = str(body).lower()

    assert response.status_code == 500
    assert body["success"] is False
    assert "db password leaked" not in text


def test_query_endpoint_stays_disabled_without_explicit_flag(monkeypatch):
    monkeypatch.setenv("SANITY_PROJECT_ID", "demo-project")
    monkeypatch.setenv("SANITY_TOKEN", "demo-token")
    monkeypatch.setenv("SANITY_DATASET", "production")
    monkeypatch.setenv("DEBUG", "true")
    monkeypatch.delenv("SANITY_DEBUG_QUERY_ENABLED", raising=False)

    app = catalog_fastapi_app.create_app()
    with TestClient(app) as test_client:
        response = test_client.post("/api/products/query", json={"query": '*[_type == "product"]'})

    assert response.status_code == 403
