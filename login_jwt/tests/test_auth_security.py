"""Security-focused tests for auth endpoints."""

from __future__ import annotations


def _json(response) -> dict:
    data = response.json() if hasattr(response, "json") else response.get_json()
    assert isinstance(data, dict)
    return data


def test_me_requires_authorization_header(client):
    response = client.get("/auth/me")

    assert response.status_code == 401
    data = _json(response)
    assert data["error"] == "Missing Authorization Header"


def test_register_rejects_non_object_json(client):
    response = client.post(
        "/auth/register",
        content='["not-an-object"]',
        headers={"Content-Type": "application/json"},
    )

    assert response.status_code == 400
    data = _json(response)
    assert data["message"] == "No data provided"


def test_register_rejects_weak_password(client, user_payload):
    payload = dict(user_payload)
    payload["password"] = "weakpass"
    response = client.post("/auth/register", json=payload)

    assert response.status_code == 400
    data = _json(response)
    assert data["message"] == "Validation error"
    assert "password" in data["errors"]


def test_login_locks_account_after_five_failed_attempts(client, registered_user):
    for attempt in range(1, 6):
        response = client.post(
            "/auth/login",
            json={"email": registered_user["email"], "password": "WrongPass1"},
        )
        if attempt < 5:
            assert response.status_code == 401
        else:
            assert response.status_code == 403
            data = _json(response)
            assert "locked" in data["message"].lower()

    valid_login = client.post(
        "/auth/login",
        json={
            "email": registered_user["email"],
            "password": registered_user["password"],
        },
    )
    assert valid_login.status_code == 403


def test_refresh_rejects_access_token(client, auth_tokens):
    response = client.post(
        "/auth/refresh",
        headers={"Authorization": f"Bearer {auth_tokens['access_token']}"},
    )

    assert response.status_code in (401, 422)
    assert response.status_code != 200


def test_logout_rejects_invalid_refresh_token(client, auth_tokens):
    response = client.post(
        "/auth/logout",
        json={"refresh_token": "invalid-refresh-token"},
        headers={"Authorization": f"Bearer {auth_tokens['access_token']}"},
    )

    assert response.status_code == 400
    data = _json(response)
    assert data["message"] == "Invalid refresh token provided"


def test_login_with_injection_like_email_does_not_crash(client):
    response = client.post(
        "/auth/login",
        json={"email": "' OR 1=1 --@x.com", "password": "AnyPass123"},
    )

    assert response.status_code in (400, 401)
