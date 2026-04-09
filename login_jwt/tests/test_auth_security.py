"""Security-focused tests for auth endpoints."""

from __future__ import annotations

from datetime import UTC, datetime, timedelta

from login_jwt.persistence.models import RefreshToken, RevokedToken, User


def _json(response) -> dict:
    data = response.json() if hasattr(response, "json") else response.get_json()
    assert isinstance(data, dict)
    return data


def test_me_requires_authorization_header(client):
    response = client.get("/auth/me")

    assert response.status_code == 401
    data = _json(response)
    assert data["error"] == "Missing Authorization Header"


def test_register_rejects_non_object_json(client):
    response = client.post(
        "/auth/register",
        content='["not-an-object"]',
        headers={"Content-Type": "application/json"},
    )

    assert response.status_code == 400
    data = _json(response)
    assert data["message"] == "Validation error"
    assert "body" in data["errors"]


def test_register_rejects_weak_password(client, user_payload):
    payload = dict(user_payload)
    payload["password"] = "weakpass"
    response = client.post("/auth/register", json=payload)

    assert response.status_code == 400
    data = _json(response)
    assert data["message"] == "Validation error"
    assert "password" in data["errors"]


def test_login_locks_account_after_five_failed_attempts(client, registered_user):
    for attempt in range(1, 6):
        response = client.post(
            "/auth/login",
            json={"email": registered_user["email"], "password": "WrongPass1"},
        )
        if attempt < 5:
            assert response.status_code == 401
        else:
            assert response.status_code == 403
            data = _json(response)
            assert "locked" in data["message"].lower()

    valid_login = client.post(
        "/auth/login",
        json={
            "email": registered_user["email"],
            "password": registered_user["password"],
        },
    )
    assert valid_login.status_code == 403


def test_refresh_rejects_access_token(client, auth_tokens):
    response = client.post(
        "/auth/refresh",
        headers={"Authorization": f"Bearer {auth_tokens['access_token']}"},
    )

    assert response.status_code in (401, 422)
    assert response.status_code != 200


def test_logout_rejects_invalid_refresh_token(client, auth_tokens):
    response = client.post(
        "/auth/logout",
        json={"refresh_token": "invalid-refresh-token"},
        headers={"Authorization": f"Bearer {auth_tokens['access_token']}"},
    )

    assert response.status_code == 400
    data = _json(response)
    assert data["message"] == "Invalid refresh token provided"


def test_login_with_injection_like_email_does_not_crash(client):
    response = client.post(
        "/auth/login",
        json={"email": "' OR 1=1 --@x.com", "password": "AnyPass123"},
    )

    assert response.status_code in (400, 401)


def test_login_does_not_store_refresh_token_in_plaintext(client, registered_user):
    login_response = client.post(
        "/auth/login",
        json={
            "email": registered_user["email"],
            "password": registered_user["password"],
        },
    )
    assert login_response.status_code == 200
    payload = _json(login_response)
    refresh_token = payload["refresh_token"]

    session_gen = client.app.state.db_manager.get_session()
    db = next(session_gen)
    try:
        token_record = db.query(RefreshToken).filter(RefreshToken.user_id == payload["user"]["id"]).first()
        assert token_record is not None
        assert token_record.token != refresh_token
        assert len(token_record.token) == 64
    finally:
        session_gen.close()


def test_register_uses_configured_bcrypt_rounds(client, user_payload):
    response = client.post("/auth/register", json=user_payload)

    assert response.status_code == 201
    payload = _json(response)

    session_gen = client.app.state.db_manager.get_session()
    db = next(session_gen)
    try:
        created_user = db.get(User, payload["user"]["id"])
        assert created_user is not None
        assert created_user.password_hash.startswith("$2b$04$")
    finally:
        session_gen.close()


def test_login_cleans_up_expired_refresh_and_revoked_tokens(client, registered_user):
    session_gen = client.app.state.db_manager.get_session()
    db = next(session_gen)
    try:
        user = db.query(User).filter(User.email == registered_user["email"]).first()
        assert user is not None
        db.add(
            RefreshToken(
                token="f" * 64,
                user_id=user.id,
                expires_at=datetime.now(UTC) - timedelta(days=2),
                jti="expired-refresh-token-jti",
                revoked=True,
                revoked_at=datetime.now(UTC) - timedelta(days=2),
            )
        )
        db.add(
            RevokedToken(
                jti="expired-access-token-jti",
                token_type="access",
                user_id=user.id,
                expires_at=datetime.now(UTC) - timedelta(days=2),
                reason="expired-test",
            )
        )
        db.commit()
    finally:
        session_gen.close()

    login_response = client.post(
        "/auth/login",
        json={
            "email": registered_user["email"],
            "password": registered_user["password"],
        },
    )
    assert login_response.status_code == 200

    session_gen = client.app.state.db_manager.get_session()
    db = next(session_gen)
    try:
        expired_refresh = (
            db.query(RefreshToken).filter(RefreshToken.jti == "expired-refresh-token-jti").first()
        )
        expired_revoked = (
            db.query(RevokedToken).filter(RevokedToken.jti == "expired-access-token-jti").first()
        )
        assert expired_refresh is None
        assert expired_revoked is None
    finally:
        session_gen.close()
