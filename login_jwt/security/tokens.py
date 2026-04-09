"""Creacion de JWT y utilidades generales de tokens."""

from __future__ import annotations

import hashlib
import uuid
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from typing import Any

import jwt
from fastapi import HTTPException

from login_jwt.persistence.models import User


@dataclass
class TokenConfig:
    secret_key: str
    algorithm: str
    access_expires: timedelta
    refresh_expires: timedelta


class TokenManager:
    """Encapsula las reglas de claims para access y refresh tokens."""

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
    """Hashea refresh tokens antes de persistirlos."""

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
