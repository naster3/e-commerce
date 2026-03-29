"""Pytest fixtures for login_jwt service."""

from __future__ import annotations

import sys
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

SERVICE_ROOT = Path(__file__).resolve().parents[1]
ROOT_DIR = SERVICE_ROOT.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from login_jwt.app import create_app


@pytest.fixture()
def fastapi_app():
    """Create isolated testing app and database schema."""
    fastapi_app = create_app("testing")
    db_manager = fastapi_app.state.db_manager
    db_manager.drop_all()
    db_manager.create_all()
    try:
        yield fastapi_app
    finally:
        db_manager.remove()
        db_manager.drop_all()


@pytest.fixture()
def client(fastapi_app):
    """FastAPI test client."""
    with TestClient(fastapi_app) as test_client:
        yield test_client


@pytest.fixture()
def user_payload():
    """Default valid user payload."""
    return {
        "email": "tester@example.com",
        "username": "tester",
        "password": "StrongPass1",
        "first_name": "Test",
        "last_name": "User",
    }


@pytest.fixture()
def registered_user(client, user_payload):
    """Create user through register endpoint."""
    response = client.post("/auth/register", json=user_payload)
    assert response.status_code == 201
    return user_payload


@pytest.fixture()
def auth_tokens(client, registered_user):
    """Login and return access/refresh tokens."""
    response = client.post(
        "/auth/login",
        json={
            "email": registered_user["email"],
            "password": registered_user["password"],
        },
    )
    assert response.status_code == 200
    payload = response.json() if hasattr(response, "json") else response.get_json()
    assert isinstance(payload, dict)
    return {
        "access_token": payload["access_token"],
        "refresh_token": payload["refresh_token"],
    }
