"""Security regression tests for shared auth behavior."""

from __future__ import annotations

from datetime import UTC, datetime, timedelta

import jwt
import pytest
from flask import Flask, jsonify

from shared.security.auth import AuthConfig, SharedAuth


def _build_client(auth: SharedAuth):
    app = Flask(__name__)
    app.config["TESTING"] = True

    @app.route("/protected", methods=["GET"])
    @auth.require_auth(allow_api_key=True)
    def protected():
        return jsonify({"ok": True}), 200

    return app.test_client()


def test_invalid_bearer_token_is_not_treated_as_api_key():
    auth = SharedAuth(
        AuthConfig(
            jwt_secret_key="x" * 32,
            jwt_algorithm="HS256",
            api_key="test-key",
            environment="development",
        )
    )
    client = _build_client(auth)

    response = client.get("/protected", headers={"Authorization": "Bearer invalid.token.here"})

    assert response.status_code == 401
    assert response.get_json()["error"] == "UNAUTHORIZED"


def test_missing_api_key_configuration_rejects_x_api_key_even_in_development():
    auth = SharedAuth(
        AuthConfig(
            jwt_secret_key="x" * 32,
            jwt_algorithm="HS256",
            api_key="",
            environment="development",
        )
    )
    client = _build_client(auth)

    response = client.get("/protected", headers={"X-API-Key": "any-value"})

    assert response.status_code == 401
    assert response.get_json()["error"] == "UNAUTHORIZED"


def test_valid_x_api_key_is_accepted_when_configured():
    auth = SharedAuth(
        AuthConfig(
            jwt_secret_key="x" * 32,
            jwt_algorithm="HS256",
            api_key="test-key",
            environment="production",
        )
    )
    client = _build_client(auth)

    response = client.get("/protected", headers={"X-API-Key": "test-key"})

    assert response.status_code == 200
    assert response.get_json()["ok"] is True


def test_valid_jwt_is_accepted():
    auth = SharedAuth(
        AuthConfig(
            jwt_secret_key="x" * 32,
            jwt_algorithm="HS256",
            api_key="test-key",
            environment="production",
        )
    )
    client = _build_client(auth)
    token = auth.generate_jwt("user-1")

    response = client.get("/protected", headers={"Authorization": f"Bearer {token}"})

    assert response.status_code == 200
    assert response.get_json()["ok"] is True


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
    client = _build_client(auth)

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

    new_response = client.get("/protected", headers={"Authorization": f"Bearer {new_token}"})
    old_response = client.get("/protected", headers={"Authorization": f"Bearer {old_token}"})

    assert new_response.status_code == 200
    assert old_response.status_code == 200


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
    client = _build_client(auth)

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

    response = client.get("/protected", headers={"Authorization": f"Bearer {rogue_token}"})

    assert response.status_code == 401


def test_auth_config_from_env_fails_in_production_without_jwt_key(monkeypatch):
    monkeypatch.setenv("FLASK_ENV", "production")
    monkeypatch.setenv("SECRETS_STRICT", "true")
    monkeypatch.setenv("JWT_ALGORITHM", "HS256")
    monkeypatch.delenv("JWT_SECRET_KEY", raising=False)
    monkeypatch.delenv("JWT_SECRET", raising=False)
    monkeypatch.delenv("JWT_SIGNING_KEYS_JSON", raising=False)

    with pytest.raises(ValueError, match="Missing JWT key material for HS algorithm"):
        AuthConfig.from_env(environment="production")
