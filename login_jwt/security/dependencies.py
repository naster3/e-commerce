"""Dependencias reutilizables de FastAPI para access y refresh tokens."""

from __future__ import annotations

from typing import Any

import jwt
from fastapi import Header, Request
from sqlalchemy.orm import Session

from login_jwt.persistence.models import RefreshToken, User

from .state import ensure_not_revoked, load_user
from .tokens import TokenManager, auth_error, extract_bearer_token, hash_refresh_token


def create_access_user_dependency(token_manager: TokenManager, session_factory):
    """Construye la dependencia que resuelve el usuario actual desde un access token."""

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

            # ``request.state`` es el canal de hand-off entre la dependencia de
            # auth y el codigo protegido. Asi logout o cambio de password pueden
            # revocar exactamente el token con el que entro la request.
            request.state.jwt_payload = payload
            request.state.current_user = user
            return user
        finally:
            if managed_session is not None:
                managed_session.close()

    return dependency


def create_refresh_payload_dependency(token_manager: TokenManager, session_factory):
    """Construye la dependencia que valida refresh tokens contra la BD."""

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
