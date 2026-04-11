"""Security regression tests for framework-agnostic shared auth behavior."""

from __future__ import annotations

from datetime import UTC, datetime, timedelta

import jwt
import pytest

import shared.security.core as shared_auth_module
from shared.security.core import AuthConfig, SharedAuth


def test_invalid_bearer_token_is_not_treated_as_api_key():
    auth = SharedAuth(
        AuthConfig(
            jwt_secret_key="x" * 32,
            jwt_algorithm="HS256",
            api_key="test-key",
            environment="development",
        )
    )

    assert auth.normalize_token("Bearer invalid.token.here") == "invalid.token.here"
    assert auth.verify_jwt("Bearer invalid.token.here") is None
    assert auth.verify_api_key(None) is False


def test_missing_api_key_configuration_rejects_x_api_key_even_in_development():
    auth = SharedAuth(
        AuthConfig(
            jwt_secret_key="x" * 32,
            jwt_algorithm="HS256",
            api_key="",
            environment="development",
        )
    )

    assert auth.verify_api_key("any-value") is False


def test_valid_x_api_key_is_accepted_when_configured():
    auth = SharedAuth(
        AuthConfig(
            jwt_secret_key="x" * 32,
            jwt_algorithm="HS256",
            api_key="test-key",
            environment="production",
        )
    )

    assert auth.verify_api_key("test-key") is True


def test_valid_jwt_is_accepted():
    auth = SharedAuth(
        AuthConfig(
            jwt_secret_key="x" * 32,
            jwt_algorithm="HS256",
            api_key="test-key",
            environment="production",
        )
    )
    token = auth.generate_jwt("user-1")

    payload = auth.verify_jwt(token)

    assert payload is not None
    assert payload["user_id"] == "user-1"


def test_jwt_rotation_accepts_tokens_signed_with_previous_kid():
    auth = SharedAuth(
        AuthConfig(
            jwt_algorithm="HS256",
            jwt_active_kid="v2",
            jwt_signing_keys={
                "v1": "old-secret-key-which-is-long-enough-123456",
                "v2": "new-secret-key-which-is-long-enough-123456",
            },
            jwt_verification_keys={
                "v1": "old-secret-key-which-is-long-enough-123456",
                "v2": "new-secret-key-which-is-long-enough-123456",
            },
            environment="production",
        )
    )

    new_token = auth.generate_jwt("user-new")
    old_payload = {
        "user_id": "user-old",
        "exp": datetime.now(UTC) + timedelta(minutes=10),
        "iat": datetime.now(UTC),
        "jti": "legacy-jti",
    }
    old_token = jwt.encode(
        old_payload,
        "old-secret-key-which-is-long-enough-123456",
        algorithm="HS256",
        headers={"kid": "v1"},
    )

    new_payload = auth.verify_jwt(new_token)
    old_payload_verified = auth.verify_jwt(old_token)

    assert new_payload is not None
    assert old_payload_verified is not None


def test_jwt_rotation_rejects_unknown_kid():
    auth = SharedAuth(
        AuthConfig(
            jwt_algorithm="HS256",
            jwt_active_kid="v2",
            jwt_signing_keys={
                "v2": "new-secret-key-which-is-long-enough-123456",
            },
            jwt_verification_keys={
                "v2": "new-secret-key-which-is-long-enough-123456",
            },
            environment="production",
        )
    )

    rogue_payload = {
        "user_id": "attacker",
        "exp": datetime.now(UTC) + timedelta(minutes=10),
        "iat": datetime.now(UTC),
        "jti": "rogue-jti",
    }
    rogue_token = jwt.encode(
        rogue_payload,
        "rogue-secret-key-which-is-long-enough-123456",
        algorithm="HS256",
        headers={"kid": "v1"},
    )

    assert auth.verify_jwt(rogue_token) is None


def test_auth_config_from_env_fails_in_production_without_jwt_key(monkeypatch):
    monkeypatch.setenv("APP_ENV", "production")
    monkeypatch.delenv("FLASK_ENV", raising=False)
    monkeypatch.setenv("SECRETS_STRICT", "true")
    monkeypatch.setenv("JWT_ALGORITHM", "HS256")
    monkeypatch.setattr(shared_auth_module, "get_secret", lambda *_args, default="": default)
    monkeypatch.setattr(
        shared_auth_module,
        "get_secret_json",
        lambda *_args, default=None: {} if default is None else default,
    )
    monkeypatch.delenv("JWT_SECRET_KEY", raising=False)
    monkeypatch.delenv("JWT_SECRET_KEY_FILE", raising=False)
    monkeypatch.delenv("JWT_SECRET", raising=False)
    monkeypatch.delenv("JWT_SECRET_FILE", raising=False)
    monkeypatch.delenv("JWT_SIGNING_KEYS_JSON", raising=False)
    monkeypatch.delenv("JWT_VERIFICATION_KEYS_JSON", raising=False)

    with pytest.raises(ValueError, match="Missing JWT key material for HS algorithm"):
        AuthConfig.from_env(environment="production")
