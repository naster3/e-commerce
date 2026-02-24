"""Integration tests for cart API (normal flows)."""

import json


class TestCartAPI:
    """Integration tests for core cart endpoints."""

    def test_health_check(self, client):
        response = client.get("/api/v1/health")
        assert response.status_code == 200
        data = json.loads(response.data)
        assert data["status"] == "healthy"

    def test_docs_endpoint(self, client):
        response = client.get("/api/v1/docs")
        assert response.status_code == 200
        data = json.loads(response.data)
        assert data["service"] == "Shopping Cart Service"

    def test_create_cart(self, client, auth_headers):
        response = client.post(
            "/api/v1/carts",
            data=json.dumps({"currency": "DOP"}),
            content_type="application/json",
            headers=auth_headers,
        )
        assert response.status_code == 201
        data = json.loads(response.data)
        assert "id" in data
        assert data["currency"] == "DOP"
        assert data["status"] == "active"

    def test_get_cart(self, client, auth_headers):
        create_response = client.post(
            "/api/v1/carts",
            data=json.dumps({}),
            content_type="application/json",
            headers=auth_headers,
        )
        cart_id = json.loads(create_response.data)["id"]

        response = client.get(f"/api/v1/carts/{cart_id}", headers=auth_headers)
        assert response.status_code == 200
        data = json.loads(response.data)
        assert data["id"] == cart_id

    def test_add_item_to_cart(self, client, auth_headers):
        create_response = client.post(
            "/api/v1/carts",
            data=json.dumps({}),
            content_type="application/json",
            headers=auth_headers,
        )
        cart_id = json.loads(create_response.data)["id"]

        item_data = {
            "sku": "SHIRT-001",
            "name": "Camisa azul",
            "qty": 2,
            "unit_price": "29.99",
        }
        response = client.post(
            f"/api/v1/carts/{cart_id}/items",
            data=json.dumps(item_data),
            content_type="application/json",
            headers=auth_headers,
        )
        assert response.status_code == 200
        data = json.loads(response.data)
        assert len(data["items"]) == 1
        assert data["items"][0]["sku"] == "SHIRT-001"
        assert data["subtotal"]["amount"] == "59.98"

    def test_update_item_quantity(self, client, auth_headers):
        create_response = client.post(
            "/api/v1/carts",
            data=json.dumps({}),
            content_type="application/json",
            headers=auth_headers,
        )
        cart_id = json.loads(create_response.data)["id"]

        item_data = {
            "sku": "SHIRT-001",
            "name": "Camisa azul",
            "qty": 2,
            "unit_price": "29.99",
        }
        add_response = client.post(
            f"/api/v1/carts/{cart_id}/items",
            data=json.dumps(item_data),
            content_type="application/json",
            headers=auth_headers,
        )
        item_id = json.loads(add_response.data)["items"][0]["id"]

        response = client.patch(
            f"/api/v1/carts/{cart_id}/items/{item_id}",
            data=json.dumps({"qty": 5}),
            content_type="application/json",
            headers=auth_headers,
        )
        assert response.status_code == 200
        data = json.loads(response.data)
        assert data["items"][0]["qty"] == 5
        assert data["subtotal"]["amount"] == "149.95"

    def test_remove_item_from_cart(self, client, auth_headers):
        create_response = client.post(
            "/api/v1/carts",
            data=json.dumps({}),
            content_type="application/json",
            headers=auth_headers,
        )
        cart_id = json.loads(create_response.data)["id"]

        item_data = {
            "sku": "SHIRT-001",
            "name": "Camisa azul",
            "qty": 2,
            "unit_price": "29.99",
        }
        add_response = client.post(
            f"/api/v1/carts/{cart_id}/items",
            data=json.dumps(item_data),
            content_type="application/json",
            headers=auth_headers,
        )
        item_id = json.loads(add_response.data)["items"][0]["id"]

        response = client.delete(
            f"/api/v1/carts/{cart_id}/items/{item_id}",
            headers=auth_headers,
        )
        assert response.status_code == 200
        data = json.loads(response.data)
        assert len(data["items"]) == 0

    def test_calculate_prices(self, client, auth_headers):
        create_response = client.post(
            "/api/v1/carts",
            data=json.dumps({}),
            content_type="application/json",
            headers=auth_headers,
        )
        cart_id = json.loads(create_response.data)["id"]

        item_data = {
            "sku": "SHIRT-001",
            "name": "Camisa azul",
            "qty": 2,
            "unit_price": "100.00",
        }
        client.post(
            f"/api/v1/carts/{cart_id}/items",
            data=json.dumps(item_data),
            content_type="application/json",
            headers=auth_headers,
        )

        response = client.get(f"/api/v1/carts/{cart_id}/prices", headers=auth_headers)
        assert response.status_code == 200
        data = json.loads(response.data)
        assert data["subtotal"]["amount"] == "200.00"
        assert data["tax_total"]["amount"] == "36.00"
        assert data["grand_total"]["amount"] == "236.00"

    def test_checkout(self, client, auth_headers):
        create_response = client.post(
            "/api/v1/carts",
            data=json.dumps({}),
            content_type="application/json",
            headers=auth_headers,
        )
        cart_id = json.loads(create_response.data)["id"]

        item_data = {
            "sku": "SHIRT-001",
            "name": "Camisa azul",
            "qty": 2,
            "unit_price": "29.99",
        }
        client.post(
            f"/api/v1/carts/{cart_id}/items",
            data=json.dumps(item_data),
            content_type="application/json",
            headers=auth_headers,
        )

        response = client.post(f"/api/v1/carts/{cart_id}/checkout", headers=auth_headers)
        assert response.status_code == 200
        data = json.loads(response.data)
        assert data["status"] == "checked_out"

