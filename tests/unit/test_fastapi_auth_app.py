from __future__ import annotations

import os
import runpy
import sys
from importlib import import_module
from pathlib import Path
from types import SimpleNamespace

from fastapi.testclient import TestClient

import login_jwt
from login_jwt.api import create_app

auth_config = import_module("login_jwt.config.settings")
auth_app_module = import_module("login_jwt.api.app")

auth_entrypoint = import_module("login_jwt.app")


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


def test_fastapi_auth_uses_cors_origins_from_settings(monkeypatch):
    custom_settings = SimpleNamespace(
        ENV_NAME="testing",
        SQLALCHEMY_DATABASE_URI="sqlite:///:memory:",
        SQLALCHEMY_ECHO=False,
        JWT_SECRET_KEY="test-jwt-secret-key-with-min-32-bytes",
        JWT_ALGORITHM="HS256",
        JWT_ACCESS_TOKEN_EXPIRES=auth_app_module.get_settings("testing").JWT_ACCESS_TOKEN_EXPIRES,
        JWT_REFRESH_TOKEN_EXPIRES=auth_app_module.get_settings("testing").JWT_REFRESH_TOKEN_EXPIRES,
        CORS_ORIGINS=["https://storefront.example.com"],
    )

    monkeypatch.setattr(auth_app_module, "get_settings", lambda _config_name=None: custom_settings)
    app = auth_app_module.create_app("testing")

    cors_middleware = next(
        middleware for middleware in app.user_middleware if middleware.cls.__name__ == "CORSMiddleware"
    )
    assert cors_middleware.kwargs["allow_origins"] == custom_settings.CORS_ORIGINS


def test_login_jwt_package_exports_entrypoint_api():
    assert login_jwt.create_app is auth_entrypoint.create_app
    assert login_jwt.get_runtime_settings is auth_entrypoint.get_runtime_settings
    assert auth_config.get_config("testing").ENV_NAME == "testing"


def test_login_jwt_testing_config_uses_temp_database_path():
    testing_config = auth_config.get_config("testing")
    repo_service_root = Path.cwd() / "login_jwt"

    assert "todo_test.db" in testing_config.SQLALCHEMY_DATABASE_URI
    assert str(repo_service_root) not in testing_config.SQLALCHEMY_DATABASE_URI


def test_login_jwt_app_module_uses_factory_import_string_for_uvicorn(monkeypatch):
    captured: dict[str, object] = {}

    monkeypatch.setenv("APP_ENV", "testing")

    def fake_run(app_path: str, *, host: str, port: int, reload: bool, factory: bool):
        captured.update(
            {
                "app_path": app_path,
                "host": host,
                "port": port,
                "reload": reload,
                "factory": factory,
            }
        )

    monkeypatch.setattr("uvicorn.run", fake_run)
    monkeypatch.setenv("PYTHONPATH", os.environ.get("PYTHONPATH", ""))

    expected_host, expected_port, expected_debug = auth_entrypoint.get_runtime_settings("testing")

    sys.modules.pop("login_jwt.app", None)
    runpy.run_module("login_jwt.app", run_name="__main__")

    assert captured == {
        "app_path": "login_jwt.app:create_app",
        "host": expected_host,
        "port": expected_port,
        "reload": expected_debug,
        "factory": True,
    }
