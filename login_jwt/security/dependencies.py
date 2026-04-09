"""Reusable FastAPI dependencies for access and refresh tokens."""

from __future__ import annotations

from typing import Any

import jwt
from fastapi import Header, Request
from sqlalchemy.orm import Session

from login_jwt.persistence.models import RefreshToken, User

from .state import ensure_not_revoked, load_user
from .tokens import TokenManager, auth_error, extract_bearer_token, hash_refresh_token


def create_access_user_dependency(token_manager: TokenManager, session_factory):
    """Build the dependency that turns a bearer access token into the current user."""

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

            # ``request.state`` is the hand-off channel between auth dependency
            # and protected route/service code. It lets downstream logic revoke
            # the exact access token used for logout or password changes.
            request.state.jwt_payload = payload
            request.state.current_user = user
            return user
        finally:
            if managed_session is not None:
                managed_session.close()

    return dependency


def create_refresh_payload_dependency(token_manager: TokenManager, session_factory):
    """Build the dependency that validates refresh tokens against DB state."""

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
