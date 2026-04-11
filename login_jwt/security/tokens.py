"""Creacion y utilidades de tokens JWT.

Este modulo concentra las reglas comunes para:
- emitir access y refresh tokens,
- decodificar claims ya firmados,
- hashear refresh tokens antes de guardarlos,
- extraer el bearer token del header HTTP,
- y traducir errores de autenticacion a ``HTTPException``.

La idea es que el resto del servicio no tenga que reconstruir estas reglas ni
duplicar detalles de seguridad alrededor de claims, expiracion o parsing.
"""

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
    """Configuracion minima para emitir y validar JWT del servicio.

    Separamos esta configuracion para poder inyectarla desde settings y para
    facilitar pruebas con expiraciones cortas o secretos controlados.
    """

    secret_key: str
    algorithm: str
    access_expires: timedelta
    refresh_expires: timedelta


class TokenManager:
    """Encapsula las reglas de claims para access y refresh tokens.

    El manager no conoce persistencia ni revocacion; su responsabilidad es
    exclusivamente construir y leer JWT con el shape esperado por el servicio.
    """

    def __init__(self, config: TokenConfig):
        self.config = config

    def create_access_token(self, user: User) -> str:
        """Emitir un access token con la expiracion corta del servicio."""
        return self._encode(user, token_type="access", expires_delta=self.config.access_expires)

    def create_refresh_token(self, user: User) -> str:
        """Emitir un refresh token con vida mas larga para rotacion."""
        return self._encode(user, token_type="refresh", expires_delta=self.config.refresh_expires)

    def decode_token(self, token: str) -> dict[str, Any]:
        """Decodificar y validar firma/algoritmo del JWT recibido."""
        return jwt.decode(
            token,
            self.config.secret_key,
            algorithms=[self.config.algorithm],
        )

    def _encode(self, user: User, *, token_type: str, expires_delta: timedelta) -> str:
        """Construir el payload base que comparten access y refresh tokens."""
        now = datetime.now(UTC)
        payload: dict[str, Any] = {
            # ``sub`` y ``user_id`` se mantienen juntos por compatibilidad con
            # consumidores viejos y codigo mas nuevo del servicio.
            "sub": str(user.id),
            "user_id": str(user.id),
            # ``type`` permite distinguir access de refresh sin depender de la ruta.
            "type": token_type,
            # ``jti`` identifica una emision concreta para revocacion y rotacion.
            "jti": str(uuid.uuid4()),
            "iat": now,
            "exp": now + expires_delta,
        }
        return jwt.encode(payload, self.config.secret_key, algorithm=self.config.algorithm)


def hash_refresh_token(token: str) -> str:
    """Hashear refresh tokens antes de persistirlos.

    Nunca guardamos el refresh token plano en base de datos. Si la tabla se
    filtra, el atacante no deberia poder reutilizar directamente los tokens.
    """

    return hashlib.sha256(token.encode("utf-8")).hexdigest()


def extract_bearer_token(authorization: str | None) -> str | None:
    """Extraer el token cuando el header usa el esquema ``Bearer``."""

    if not authorization:
        return None
    parts = authorization.split()
    # Solo aceptamos el formato exacto ``Bearer <token>`` para evitar ambiguedad.
    if len(parts) == 2 and parts[0].lower() == "bearer":
        return parts[1]
    return None


def auth_error(status_code: int, error: str, message: str) -> HTTPException:
    """Construir errores HTTP con el envelope uniforme del servicio auth."""
    return HTTPException(status_code=status_code, detail={"error": error, "message": message})


def token_exp_to_datetime(payload: dict[str, Any]) -> datetime:
    """Normalizar el claim ``exp`` a ``datetime`` UTC para comparaciones seguras."""
    exp_value = payload.get("exp")
    if exp_value is None:
        raise ValueError("Token payload does not contain exp claim")
    return datetime.fromtimestamp(int(exp_value), tz=UTC)
