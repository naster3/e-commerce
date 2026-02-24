"""Pytest configuration for shopping cart service."""

import os

import pytest

# Testing environment defaults.
os.environ["DATABASE_URL"] = "sqlite:///:memory:"
os.environ["REDIS_ENABLED"] = "false"
os.environ["SQL_ECHO"] = "false"
os.environ["JWT_SECRET_KEY"] = "test-jwt-secret-key-with-min-32-bytes"

from app import create_app
from infrastructure import db_config
from infrastructure.security import auth as auth_module


@pytest.fixture
def app():
    """Build Flask app for tests."""
    auth_module._auth.config.environment = "production"
    auth_module._auth.config.api_key = "test-key"

    flask_app = create_app()
    flask_app.config["TESTING"] = True

    yield flask_app

    db_config.drop_tables()


@pytest.fixture
def client(app):
    """Flask test client fixture."""
    return app.test_client()


@pytest.fixture
def auth_headers():
    """JWT auth headers for protected endpoints."""
    token = auth_module.generate_jwt("test-user", {"roles": ["customer"]})
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture
def db_session():
    """Database session fixture."""
    db_config.create_tables()

    with db_config.get_session() as session:
        yield session

    db_config.drop_tables()
