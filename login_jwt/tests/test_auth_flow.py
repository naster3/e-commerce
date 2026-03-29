"""Functional tests for auth flow."""

from __future__ import annotations


def _json(response) -> dict:
    data = response.json() if hasattr(response, "json") else response.get_json()
    assert isinstance(data, dict)
    return data


def test_register_success(client, user_payload):
    response = client.post("/auth/register", json=user_payload)

    assert response.status_code == 201
    data = _json(response)
    assert data["message"] == "User registered successfully"
    assert data["user"]["email"] == user_payload["email"]


def test_login_success_returns_tokens(client, registered_user):
    response = client.post(
        "/auth/login",
        json={
            "email": registered_user["email"],
            "password": registered_user["password"],
        },
    )

    assert response.status_code == 200
    data = _json(response)
    assert data["message"] == "Login successful"
    assert "access_token" in data
    assert "refresh_token" in data
    assert data["token_type"] == "Bearer"


def test_me_returns_profile_with_valid_access_token(client, auth_tokens):
    response = client.get(
        "/auth/me",
        headers={"Authorization": f"Bearer {auth_tokens['access_token']}"},
    )

    assert response.status_code == 200
    data = _json(response)
    assert "user" in data
    assert data["user"]["email"] == "tester@example.com"


def test_refresh_returns_new_access_token(client, auth_tokens):
    response = client.post(
        "/auth/refresh",
        headers={"Authorization": f"Bearer {auth_tokens['refresh_token']}"},
    )

    assert response.status_code == 200
    data = _json(response)
    assert "access_token" in data
    assert data["token_type"] == "Bearer"


def test_logout_revokes_access_token(client, auth_tokens):
    logout_response = client.post(
        "/auth/logout",
        json={"refresh_token": auth_tokens["refresh_token"]},
        headers={"Authorization": f"Bearer {auth_tokens['access_token']}"},
    )
    assert logout_response.status_code == 200

    me_response = client.get(
        "/auth/me",
        headers={"Authorization": f"Bearer {auth_tokens['access_token']}"},
    )
    assert me_response.status_code == 401
    data = _json(me_response)
    assert data["error"] == "Token Revoked"


def test_change_password_invalidates_old_password(client, auth_tokens, registered_user):
    change_response = client.post(
        "/auth/change-password",
        json={
            "current_password": registered_user["password"],
            "new_password": "NewStrongPass2",
        },
        headers={"Authorization": f"Bearer {auth_tokens['access_token']}"},
    )
    assert change_response.status_code == 200

    old_login = client.post(
        "/auth/login",
        json={
            "email": registered_user["email"],
            "password": registered_user["password"],
        },
    )
    assert old_login.status_code == 401

    new_login = client.post(
        "/auth/login",
        json={
            "email": registered_user["email"],
            "password": "NewStrongPass2",
        },
    )
    assert new_login.status_code == 200
