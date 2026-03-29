"""Pytest configuration for shopping cart service."""

import os
import sys
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

ROOT_DIR = Path(__file__).resolve().parents[2]
SERVICE_ROOT = ROOT_DIR / "shooping"
TEST_DB_PATH = ROOT_DIR / ".runtime" / "data" / "shooping_test.db"

# Testing environment defaults.
os.environ["DATABASE_URL"] = f"sqlite:///{TEST_DB_PATH.as_posix()}"
os.environ["REDIS_ENABLED"] = "false"
os.environ["SQL_ECHO"] = "false"
os.environ["JWT_SECRET_KEY"] = "test-jwt-secret-key-with-min-32-bytes"


def _prioritize_path(path: Path) -> None:
    path_str = str(path)
    if path_str in sys.path:
        sys.path.remove(path_str)
    sys.path.insert(0, path_str)


_prioritize_path(ROOT_DIR)
_prioritize_path(SERVICE_ROOT)

for name in list(sys.modules.keys()):
    if not any(name == alias or name.startswith(f"{alias}.") for alias in ("domain", "infrastructure", "application", "schemas", "api", "config")):
        continue
    module = sys.modules.get(name)
    module_file = getattr(module, "__file__", "") if module is not None else ""
    if module_file and str(SERVICE_ROOT) not in module_file:
        sys.modules.pop(name, None)

from shooping.app import create_app
from shooping.infrastructure import db_config
from shooping.infrastructure.security import auth as auth_module


@pytest.fixture
def fastapi_app():
    """Build FastAPI app for tests."""
    auth_module._auth.config.environment = "production"
    auth_module._auth.config.api_key = "test-key"
    db_config.create_tables()

    fastapi_app = create_app()

    yield fastapi_app

    db_config.drop_tables()


@pytest.fixture
def client(fastapi_app):
    """FastAPI test client fixture."""
    with TestClient(fastapi_app) as test_client:
        yield test_client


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
