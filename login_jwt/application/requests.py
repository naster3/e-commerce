"""Modelos de entrada usados por los casos de uso de autenticacion.

Estos modelos viven en la capa de aplicacion para que las reglas de entrada
del servicio no dependan de FastAPI ni de un modulo HTTP concreto.
"""

from __future__ import annotations

import re

from pydantic import BaseModel, EmailStr, Field, field_validator


class RegisterRequest(BaseModel):
    """Datos necesarios para registrar un usuario nuevo.

    Este modelo concentra la validacion de formato basica antes de que el caso
    de uso revise reglas mas profundas, como unicidad de email o username.
    """

    email: EmailStr
    username: str | None = Field(default=None, min_length=3, max_length=80)
    password: str = Field(..., min_length=8, max_length=100)
    first_name: str | None = Field(default=None, max_length=100)
    last_name: str | None = Field(default=None, max_length=100)

    @field_validator("username")
    @classmethod
    def validate_username(cls, value: str | None) -> str | None:
        """Aceptar solo usernames simples y estables para URLs o menciones."""
        if value and not re.match(r"^[a-zA-Z0-9_-]+$", value):
            raise ValueError(
                "Username can only contain letters, numbers, hyphens and underscores"
            )
        return value

    @field_validator("password")
    @classmethod
    def validate_password(cls, value: str) -> str:
        """Aplicar una politica minima de complejidad para alta de cuenta."""
        errors: list[str] = []
        # Aunque Pydantic ya valida ``min_length``, repetimos la regla aqui para
        # devolver un mensaje de negocio mas claro y consistente.
        if len(value) < 8:
            errors.append("Password must be at least 8 characters long")
        if not re.search(r"[A-Z]", value):
            errors.append("Password must contain at least one uppercase letter")
        if not re.search(r"[a-z]", value):
            errors.append("Password must contain at least one lowercase letter")
        if not re.search(r"\d", value):
            errors.append("Password must contain at least one number")
        if errors:
            raise ValueError("; ".join(errors))
        return value


class LoginRequest(BaseModel):
    """Credenciales de acceso.

    Login necesita un shape mucho mas pequeno: email y password. El resto de la
    validacion de cuenta, lockout o revocacion ocurre dentro de ``AuthService``.
    """

    email: EmailStr
    password: str


class ChangePasswordRequest(BaseModel):
    """Payload para cambio de contrasena autenticado.

    El usuario ya debe venir autenticado; este modelo solo representa la
    intencion de reemplazar la contrasena actual por una nueva.
    """

    current_password: str
    new_password: str = Field(..., min_length=8)


class LogoutRequest(BaseModel):
    """Payload opcional para cerrar tambien el refresh token actual.

    Logout puede funcionar solo con el access token presente en la request.
    Este campo permite, ademas, revocar el refresh token en uso para cerrar la
    sesion completa desde el cliente actual.
    """

    refresh_token: str | None = None
