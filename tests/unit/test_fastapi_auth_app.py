from __future__ import annotations

from fastapi.testclient import TestClient

from login_jwt.fastapi import create_app


def _build_client():
    app = create_app("testing")
    db_manager = app.state.db_manager
    db_manager.drop_all()
    db_manager.create_all()
    return app, TestClient(app)


def test_fastapi_auth_register_login_and_me():
    app, client = _build_client()

    register_response = client.post(
        "/auth/register",
        json={
            "email": "tester@example.com",
            "username": "tester",
            "password": "StrongPass1",
            "first_name": "Test",
            "last_name": "User",
        },
    )
    assert register_response.status_code == 201
    assert register_response.json()["message"] == "User registered successfully"

    login_response = client.post(
        "/auth/login",
        json={"email": "tester@example.com", "password": "StrongPass1"},
    )
    assert login_response.status_code == 200
    payload = login_response.json()
    assert payload["message"] == "Login successful"

    me_response = client.get(
        "/auth/me",
        headers={"Authorization": f"Bearer {payload['access_token']}"},
    )
    assert me_response.status_code == 200
    assert me_response.json()["user"]["email"] == "tester@example.com"

    app.state.db_manager.drop_all()
    app.state.db_manager.remove()


def test_fastapi_auth_logout_revokes_access_token():
    app, client = _build_client()

    client.post(
        "/auth/register",
        json={
            "email": "tester@example.com",
            "username": "tester",
            "password": "StrongPass1",
        },
    )
    login_response = client.post(
        "/auth/login",
        json={"email": "tester@example.com", "password": "StrongPass1"},
    )
    tokens = login_response.json()

    logout_response = client.post(
        "/auth/logout",
        json={"refresh_token": tokens["refresh_token"]},
        headers={"Authorization": f"Bearer {tokens['access_token']}"},
    )
    assert logout_response.status_code == 200

    me_response = client.get(
        "/auth/me",
        headers={"Authorization": f"Bearer {tokens['access_token']}"},
    )
    assert me_response.status_code == 401
    assert me_response.json()["error"] == "Token Revoked"

    app.state.db_manager.drop_all()
    app.state.db_manager.remove()


def test_fastapi_auth_change_password_invalidates_old_password():
    app, client = _build_client()

    client.post(
        "/auth/register",
        json={
            "email": "tester@example.com",
            "username": "tester",
            "password": "StrongPass1",
        },
    )
    login_response = client.post(
        "/auth/login",
        json={"email": "tester@example.com", "password": "StrongPass1"},
    )
    tokens = login_response.json()

    change_response = client.post(
        "/auth/change-password",
        json={"current_password": "StrongPass1", "new_password": "NewStrongPass2"},
        headers={"Authorization": f"Bearer {tokens['access_token']}"},
    )
    assert change_response.status_code == 200

    old_login = client.post(
        "/auth/login",
        json={"email": "tester@example.com", "password": "StrongPass1"},
    )
    assert old_login.status_code == 401

    new_login = client.post(
        "/auth/login",
        json={"email": "tester@example.com", "password": "NewStrongPass2"},
    )
    assert new_login.status_code == 200

    app.state.db_manager.drop_all()
    app.state.db_manager.remove()
