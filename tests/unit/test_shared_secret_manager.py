"""Tests for centralized secret manager helpers."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

import shared.security.secrets as secrets_module
from shared.security.secrets import (
    SecretManager,
    SecretManagerConfig,
    get_secret_strict,
    validate_secret_provider_connectivity,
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
    monkeypatch.setenv("APP_ENV", "production")
    monkeypatch.setenv("SECRETS_STRICT", "true")
    with pytest.raises(
        ValueError,
        match="SECRETS_PROVIDER=env is not allowed in production strict mode",
    ):
        get_secret_strict("JWT_SECRET_KEY", default_dev="dev-secret", environment="production")


def test_get_secret_strict_allows_default_in_development(monkeypatch):
    monkeypatch.setenv("APP_ENV", "development")
    monkeypatch.setenv("SECRETS_STRICT", "true")
    monkeypatch.delenv("API_KEY", raising=False)
    monkeypatch.delenv("API_KEY_FILE", raising=False)

    value = get_secret_strict("API_KEY", default_dev="dev-api-key", environment="development")

    assert value == "dev-api-key"


def test_secret_manager_disallows_env_provider_in_production_strict(monkeypatch):
    monkeypatch.setenv("APP_ENV", "production")
    monkeypatch.setenv("SECRETS_STRICT", "true")

    with pytest.raises(
        ValueError,
        match="SECRETS_PROVIDER=env is not allowed in production strict mode",
    ):
        SecretManager(SecretManagerConfig(provider="env"))


def test_external_provider_required_secret_does_not_fallback_in_production(monkeypatch):
    monkeypatch.setenv("APP_ENV", "production")
    monkeypatch.setenv("SECRETS_STRICT", "true")
    monkeypatch.setenv("SECRETS_ALLOW_FALLBACK", "false")
    monkeypatch.setenv("JWT_SECRET_KEY", "local-env-secret")

    manager = SecretManager(
        SecretManagerConfig(
            provider="vault",
            vault_addr="http://vault.local",
            vault_token="token",
        )
    )
    monkeypatch.setattr(manager, "_read_vault_secret", lambda _name: None)

    with pytest.raises(
        ValueError, match="Missing required secret in provider 'vault': JWT_SECRET_KEY"
    ):
        manager.get("JWT_SECRET_KEY", required=True)


def test_aws_provider_reads_secret(monkeypatch):
    monkeypatch.setenv("APP_ENV", "development")
    monkeypatch.delenv("SECRETS_STRICT", raising=False)

    class FakeAwsClient:
        def get_secret_value(self, SecretId: str):  # noqa: N802 - boto style
            assert SecretId == "ecommerce/API_KEY"
            return {"SecretString": "aws-api-key"}

    manager = SecretManager(
        SecretManagerConfig(
            provider="aws-secrets-manager",
            aws_region="us-east-1",
            aws_prefix="ecommerce",
        )
    )
    monkeypatch.setattr(manager, "_get_aws_client", lambda: FakeAwsClient())

    assert manager.get("API_KEY") == "aws-api-key"


def test_gcp_provider_reads_secret(monkeypatch):
    monkeypatch.setenv("APP_ENV", "development")
    monkeypatch.delenv("SECRETS_STRICT", raising=False)

    class Payload:
        data = b"gcp-webhook-key"

    class FakeResponse:
        payload = Payload()

    class FakeGcpClient:
        def access_secret_version(self, request: dict[str, str]):
            assert request["name"] == (
                "projects/demo-prj/secrets/prod-NOTIFICATION_WEBHOOK_API_KEY/versions/latest"
            )
            return FakeResponse()

    manager = SecretManager(
        SecretManagerConfig(
            provider="gcp-secret-manager",
            gcp_project_id="demo-prj",
            gcp_prefix="prod-",
        )
    )
    monkeypatch.setattr(manager, "_get_gcp_client", lambda: FakeGcpClient())

    assert manager.get("NOTIFICATION_WEBHOOK_API_KEY") == "gcp-webhook-key"


def test_get_secret_strict_with_external_provider_requires_provider_value(monkeypatch):
    monkeypatch.setenv("APP_ENV", "production")
    monkeypatch.setenv("SECRETS_STRICT", "true")
    monkeypatch.setenv("SECRETS_ALLOW_FALLBACK", "false")

    original_manager = secrets_module._manager
    manager = SecretManager(
        SecretManagerConfig(
            provider="vault",
            vault_addr="http://vault.local",
            vault_token="token",
        )
    )
    monkeypatch.setattr(manager, "_read_vault_secret", lambda _name: None)
    secrets_module._manager = manager
    try:
        with pytest.raises(
            ValueError, match="Missing required secret in provider 'vault': JWT_SECRET_KEY"
        ):
            get_secret_strict("JWT_SECRET_KEY", default_dev="dev-secret", environment="production")
    finally:
        secrets_module._manager = original_manager


def test_validate_secret_provider_connectivity_requires_probe_in_production(monkeypatch):
    monkeypatch.setenv("APP_ENV", "production")
    monkeypatch.setenv("SECRETS_STRICT", "true")
    monkeypatch.setenv("SECRETS_ALLOW_FALLBACK", "false")

    original_manager = secrets_module._manager
    manager = SecretManager(
        SecretManagerConfig(
            provider="vault",
            vault_addr="http://vault.local",
            vault_token="token",
        )
    )
    monkeypatch.setattr(manager, "_read_vault_secret", lambda _name: None)
    secrets_module._manager = manager
    try:
        with pytest.raises(
            ValueError, match="Missing required secret in provider 'vault': JWT_SECRET_KEY"
        ):
            validate_secret_provider_connectivity(environment="production")
    finally:
        secrets_module._manager = original_manager
