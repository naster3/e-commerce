from __future__ import annotations

from importlib import import_module
from pathlib import Path
from types import SimpleNamespace

import login_jwt

auth_config = import_module("login_jwt.config.settings")
auth_app_module = import_module("login_jwt.api.app")
auth_entrypoint = import_module("login_jwt.app")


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
