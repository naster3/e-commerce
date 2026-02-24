"""Tests for centralized secret manager helpers."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from shared.security.secrets import (
    SecretManager,
    SecretManagerConfig,
    get_secret_strict,
)


def test_secret_manager_reads_file_secret(monkeypatch, tmp_path: Path):
    secret_file = tmp_path / "jwt_secret.txt"
    secret_file.write_text("file-secret-value\n", encoding="utf-8")
    monkeypatch.setenv("JWT_SECRET_KEY_FILE", str(secret_file))

    manager = SecretManager(SecretManagerConfig(provider="env"))

    assert manager.get("JWT_SECRET_KEY") == "file-secret-value"


def test_secret_manager_reads_env_when_file_not_set(monkeypatch):
    monkeypatch.delenv("API_KEY_FILE", raising=False)
    monkeypatch.setenv("API_KEY", "api-key-from-env")
    manager = SecretManager(SecretManagerConfig(provider="env"))

    assert manager.get("API_KEY") == "api-key-from-env"


def test_secret_manager_reads_json_map(monkeypatch):
    monkeypatch.setenv(
        "JWT_SIGNING_KEYS_JSON",
        json.dumps({"2026-01": "key-a", "2026-02": "key-b"}),
    )
    manager = SecretManager(SecretManagerConfig(provider="env"))

    keyring = manager.get_json("JWT_SIGNING_KEYS_JSON")

    assert keyring == {"2026-01": "key-a", "2026-02": "key-b"}


def test_get_secret_strict_requires_secret_in_production(monkeypatch):
    monkeypatch.setenv("SECRETS_STRICT", "true")
    monkeypatch.delenv("JWT_SECRET_KEY", raising=False)
    monkeypatch.delenv("JWT_SECRET_KEY_FILE", raising=False)

    with pytest.raises(ValueError, match="Missing required secret: JWT_SECRET_KEY"):
        get_secret_strict("JWT_SECRET_KEY", default_dev="dev-secret", environment="production")


def test_get_secret_strict_allows_default_in_development(monkeypatch):
    monkeypatch.setenv("SECRETS_STRICT", "true")
    monkeypatch.delenv("API_KEY", raising=False)
    monkeypatch.delenv("API_KEY_FILE", raising=False)

    value = get_secret_strict("API_KEY", default_dev="dev-api-key", environment="development")

    assert value == "dev-api-key"
