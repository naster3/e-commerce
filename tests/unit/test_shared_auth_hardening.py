"""Security regression tests for shared auth behavior."""

from __future__ import annotations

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
