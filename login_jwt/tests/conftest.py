"""Pytest fixtures for login_jwt service."""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

SERVICE_ROOT = Path(__file__).resolve().parents[1]
if str(SERVICE_ROOT) not in sys.path:
    sys.path.insert(0, str(SERVICE_ROOT))

from app import create_app
from core.extensions import db


@pytest.fixture()
def app():
    """Create isolated testing app and database schema."""
    flask_app = create_app("testing")
    flask_app.config["TESTING"] = True

    with flask_app.app_context():
        db.drop_all()
        db.create_all()
        yield flask_app
        db.session.remove()
        db.drop_all()


@pytest.fixture()
def client(app):
    """Flask test client."""
    return app.test_client()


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
    payload = response.get_json()
    assert isinstance(payload, dict)
    return {
        "access_token": payload["access_token"],
        "refresh_token": payload["refresh_token"],
    }
