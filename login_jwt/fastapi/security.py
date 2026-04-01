"""JWT and auth dependencies for native FastAPI auth service."""

from __future__ import annotations

import hashlib
import uuid
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from typing import Any

import jwt
from fastapi import Header, HTTPException, Request
from sqlalchemy.orm import Session

from .models import RefreshToken, RevokedToken, User


@dataclass
class TokenConfig:
    secret_key: str
    algorithm: str
    access_expires: timedelta
    refresh_expires: timedelta


class TokenManager:
    """Encapsulate JWT claim rules for both access and refresh credentials."""

    def __init__(self, config: TokenConfig):
        self.config = config

    def create_access_token(self, user: User) -> str:
        return self._encode(user, token_type="access", expires_delta=self.config.access_expires)

    def create_refresh_token(self, user: User) -> str:
        return self._encode(user, token_type="refresh", expires_delta=self.config.refresh_expires)

    def decode_token(self, token: str) -> dict[str, Any]:
        return jwt.decode(
            token,
            self.config.secret_key,
            algorithms=[self.config.algorithm],
        )

    def _encode(self, user: User, *, token_type: str, expires_delta: timedelta) -> str:
        now = datetime.now(UTC)
        payload: dict[str, Any] = {
            "sub": str(user.id),
            "user_id": str(user.id),
            "type": token_type,
            "jti": str(uuid.uuid4()),
            "iat": now,
            "exp": now + expires_delta,
        }
        return jwt.encode(payload, self.config.secret_key, algorithm=self.config.algorithm)


def hash_refresh_token(token: str) -> str:
    """Hash refresh tokens before persisting them."""

    return hashlib.sha256(token.encode("utf-8")).hexdigest()


def extract_bearer_token(authorization: str | None) -> str | None:
    if not authorization:
        return None
    parts = authorization.split()
    if len(parts) == 2 and parts[0].lower() == "bearer":
        return parts[1]
    return None


def auth_error(status_code: int, error: str, message: str) -> HTTPException:
    return HTTPException(status_code=status_code, detail={"error": error, "message": message})


def token_exp_to_datetime(payload: dict[str, Any]) -> datetime:
    exp_value = payload.get("exp")
    if exp_value is None:
        raise ValueError("Token payload does not contain exp claim")
    return datetime.fromtimestamp(int(exp_value), tz=UTC)


def ensure_not_revoked(db: Session, payload: dict[str, Any]) -> None:
    """Reject tokens whose JTI was explicitly revoked before expiry."""

    jti = payload.get("jti")
    if not jti:
        raise auth_error(401, "Invalid Token", "Invalid token: missing jti")
    revoked = db.query(RevokedToken).filter(RevokedToken.jti == str(jti)).first()
    if revoked is not None:
        raise auth_error(401, "Token Revoked", "The token has been revoked. Please login again.")


def load_user(db: Session, payload: dict[str, Any]) -> User:
    """Resolve the token subject against the current database state."""

    user_id = payload.get("sub") or payload.get("user_id")
    try:
        normalized_user_id = int(str(user_id))
    except (TypeError, ValueError):
        raise auth_error(401, "Invalid Token", "Invalid token: invalid user")

    user = db.get(User, normalized_user_id)
    if user is None:
        raise auth_error(404, "NOT_FOUND", "User not found")
    return user


def create_access_user_dependency(token_manager: TokenManager, session_factory):
    """Build the dependency that turns a bearer access token into the current user.

    The dependency stores both the decoded payload and the resolved user on the
    request state so downstream routes can access the exact token that was used.
    """

    async def dependency(
        request: Request,
        authorization: str | None = Header(default=None),
        db: Session | None = None,
    ) -> User:
        token = extract_bearer_token(authorization)
        if not token:
            raise auth_error(401, "Missing Authorization Header", "Missing Authorization Header")

        managed_session = None
        if db is None:
            managed_session = session_factory()
            db = next(managed_session)

        try:
            try:
                payload = token_manager.decode_token(token)
            except jwt.ExpiredSignatureError:
                raise auth_error(401, "Token Expired", "The authentication token has expired. Please login again.")
            except jwt.InvalidTokenError as exc:
                raise auth_error(401, "Invalid Token", f"Invalid token: {exc}")

            if payload.get("type") != "access":
                raise auth_error(401, "Invalid Token", "Invalid token: wrong token type")

            ensure_not_revoked(db, payload)
            user = load_user(db, payload)
            request.state.jwt_payload = payload
            request.state.current_user = user
            return user
        finally:
            if managed_session is not None:
                managed_session.close()

    return dependency


def create_refresh_payload_dependency(token_manager: TokenManager, session_factory):
    """Build the dependency that validates refresh tokens against DB state.

    A refresh token is accepted only when the JWT is valid *and* its hashed
    value matches a non-revoked row in ``refresh_tokens``.
    """

    async def dependency(
        authorization: str | None = Header(default=None),
        db: Session | None = None,
    ) -> dict[str, Any]:
        token = extract_bearer_token(authorization)
        if not token:
            raise auth_error(401, "Missing Authorization Header", "Missing Authorization Header")

        managed_session = None
        if db is None:
            managed_session = session_factory()
            db = next(managed_session)

        try:
            try:
                payload = token_manager.decode_token(token)
            except jwt.ExpiredSignatureError:
                raise auth_error(401, "Token Expired", "The authentication token has expired. Please login again.")
            except jwt.InvalidTokenError as exc:
                raise auth_error(401, "Invalid Token", f"Invalid token: {exc}")

            if payload.get("type") != "refresh":
                raise auth_error(401, "Invalid Token", "Invalid token: wrong token type")

            ensure_not_revoked(db, payload)
            user = load_user(db, payload)
            jti = str(payload.get("jti", ""))
            hashed_token = hash_refresh_token(token)
            token_record = (
                db.query(RefreshToken)
                .filter(
                    RefreshToken.jti == jti,
                    RefreshToken.user_id == user.id,
                    RefreshToken.token == hashed_token,
                )
                .first()
            )
            if token_record is None or not token_record.is_valid:
                raise auth_error(401, "Invalid Token", "Refresh token revoked or expired")
            return {
                "payload": payload,
                "token": token,
                "token_record_id": token_record.id,
            }
        finally:
            if managed_session is not None:
                managed_session.close()

    return dependency


def revoke_access_token(db: Session, payload: dict[str, Any], *, reason: str, user_id: int | None) -> None:
    """Persist a revoked access token so future requests can reject it by JTI."""

    jti = str(payload.get("jti", ""))
    if not jti:
        return
    existing = db.query(RevokedToken).filter(RevokedToken.jti == jti).first()
    if existing is not None:
        return
    db.add(
        RevokedToken(
            jti=jti,
            token_type=str(payload.get("type", "access")),
            user_id=user_id,
            expires_at=token_exp_to_datetime(payload),
            reason=reason,
        )
    )
