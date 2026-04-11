from __future__ import annotations

import importlib.util
import os
from pathlib import Path

from shared.security import secrets as secrets_module
from shared.runtime import load_module_from_file


ROOT = Path(__file__).resolve().parents[2]


def _load_settings_module(module_name: str):
    file_path = ROOT / "notification-service" / "config" / "settings.py"
    return load_module_from_file(module_name, file_path, reuse_existing=False)


def test_notification_settings_default_to_hs256_outside_production(monkeypatch):
    monkeypatch.setenv("APP_ENV", "development")
    monkeypatch.setenv("SECRET_KEY", "test-secret-key-with-min-32-bytes")
    monkeypatch.setenv("JWT_SECRET_KEY", "test-jwt-secret-key-with-min-32-bytes")
    monkeypatch.delenv("JWT_ALGORITHM", raising=False)

    module = _load_settings_module("test_notification_settings_dev")

    assert module.settings.JWT_ALGORITHM == "HS256"


def test_notification_settings_keep_rs256_default_in_production(monkeypatch):
    monkeypatch.setenv("APP_ENV", "production")
    monkeypatch.setenv("SECRET_KEY", "test-secret-key-with-min-32-bytes")
    monkeypatch.setenv("JWT_SECRET_KEY", "test-jwt-secret-key-with-min-32-bytes")
    monkeypatch.delenv("JWT_ALGORITHM", raising=False)
    monkeypatch.setattr(
        secrets_module,
        "get_secret",
        lambda name, default="", required=False: os.getenv(name, default),
    )
    monkeypatch.setattr(
        secrets_module,
        "get_secret_strict",
        lambda name, *, default_dev="", environment=None: os.getenv(name, default_dev),
    )

    module = _load_settings_module("test_notification_settings_prod")

    assert module.settings.JWT_ALGORITHM == "RS256"
