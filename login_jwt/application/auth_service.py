"""Servicio orquestador de autenticacion para ``login_jwt``.

Este modulo conserva una fachada simple para los routers, pero delega la
validacion de payloads y el mantenimiento del estado de tokens a modulos mas
pequenos para que el flujo principal sea mas facil de seguir.
"""

from __future__ import annotations

from datetime import UTC, datetime
from typing import Any

import jwt
from sqlalchemy.orm import Session

from login_jwt.persistence.models import RefreshToken, User
from login_jwt.security import TokenManager, revoke_access_token

from .payloads import RequestPayload, get_field, validate_payload
from .requests import ChangePasswordRequest, LoginRequest, LogoutRequest, RegisterRequest
from .token_lifecycle import cleanup_expired_tokens, issue_refresh_token


class AuthService:
    """Orquesta los flujos principales de autenticación.

    El objetivo de esta clase es ofrecer una fachada estable a los routers:
    - recibe payloads ya parseados o estructuras equivalentes,
    - consulta y modifica el estado persistido,
    - delega detalles de JWT a `TokenManager`,
    - y mantiene la lógica de sesión en un solo punto.

    No renderiza respuestas HTTP por sí sola; devuelve `(status_code, payload)`
    para que la capa API decida cómo serializar la respuesta.
    """

    def __init__(self, db: Session, token_manager: TokenManager, settings: Any | None = None):
        self.db = db
        self.token_manager = token_manager
        self.settings = settings

    @property
    def password_hash_rounds(self) -> int:
        """Lee el costo bcrypt desde settings con fallback seguro."""

        return int(getattr(self.settings, "BCRYPT_LOG_ROUNDS", 12))

    def cleanup_expired_tokens(self) -> None:
        """Ejecuta limpieza oportunista de tokens expirados o ya inutiles."""

        cleanup_expired_tokens(self.db)

    def issue_refresh_token(self, user: User) -> str:
        """Crea y persiste el refresh token asociado al usuario indicado."""

        return issue_refresh_token(self.db, self.token_manager, user)

    def register(self, data: RegisterRequest | RequestPayload) -> tuple[int, dict]:
        """Registra un usuario nuevo si email y username siguen libres.

        El flujo hace tres cosas clave:
        - normaliza el email,
        - valida unicidad de identidad,
        - y persiste el usuario con hash de contraseña, nunca con texto plano.
        """

        payload = validate_payload(RegisterRequest, data)
        email = payload.email.lower().strip()

        if self.db.query(User).filter(User.email == email).first():
            return 400, {"message": "Validation error", "errors": {"email": ["Email already registered"]}}

        if payload.username and self.db.query(User).filter(User.username == payload.username).first():
            return 400, {"message": "Validation error", "errors": {"username": ["Username already taken"]}}

        user = User(
            email=email,
            username=payload.username,
            first_name=payload.first_name,
            last_name=payload.last_name,
            is_active=True,
            is_verified=False,
            failed_login_attempts=0,
        )
        user.set_password(payload.password, rounds=self.password_hash_rounds)
        self.db.add(user)
        self.db.commit()
        self.db.refresh(user)
        return 201, {"message": "User registered successfully", "user": user.to_dict()}

    def login(self, data: LoginRequest | RequestPayload) -> tuple[int, dict]:
        """Autentica al usuario y emite un nuevo par access/refresh.

        Antes de autenticar se ejecuta una limpieza oportunista para sacar
        tokens ya inútiles de la base de datos. Después:
        - busca al usuario,
        - aplica la política simple de bloqueo por intentos fallidos,
        - y solo si la contraseña coincide emite credenciales nuevas.
        """

        payload = validate_payload(LoginRequest, data)
        self.cleanup_expired_tokens()
        user = self.db.query(User).filter(User.email == payload.email.lower().strip()).first()

        if not user:
            return 401, {"message": "Invalid email or password"}
        if not user.is_active:
            return 403, {
                "message": (
                    "Account is locked due to multiple failed login attempts. "
                    "Please contact support."
                )
            }

        if not user.check_password(payload.password):
            # El contador se persiste para que el bloqueo sobreviva a reinicios
            # del proceso y no dependa del estado en memoria.
            user.failed_login_attempts += 1
            if user.failed_login_attempts >= 5:
                user.is_active = False
                self.db.commit()
                return 403, {"message": "Account locked due to too many failed login attempts"}
            self.db.commit()
            remaining_attempts = 5 - user.failed_login_attempts
            return 401, {"message": "Invalid email or password", "remaining_attempts": remaining_attempts}

        user.failed_login_attempts = 0
        user.last_login = datetime.now(UTC)

        access_token = self.token_manager.create_access_token(user)
        refresh_token = self.issue_refresh_token(user)
        self.db.commit()
        return 200, {
            "message": "Login successful",
            "access_token": access_token,
            "refresh_token": refresh_token,
            "token_type": "Bearer",
            "user": user.to_dict(),
        }

    def refresh(self, refresh_context: dict[str, Any]) -> tuple[int, dict]:
        """Rota un refresh token de un solo uso por un nuevo par de tokens.

        `refresh_context` ya viene validado por la capa de seguridad. Aquí solo
        se completa la parte de negocio:
        - confirmar que el usuario sigue activo,
        - invalidar el refresh actual,
        - y emitir uno nuevo junto con un access token fresco.
        """

        self.cleanup_expired_tokens()
        refresh_payload = refresh_context["payload"]
        user = self.db.get(User, int(str(refresh_payload.get("sub"))))
        if not user or not user.is_active:
            return 401, {"message": "User not found or inactive"}

        token_record = self.db.get(RefreshToken, int(refresh_context["token_record_id"]))
        if token_record is None or token_record.revoked:
            return 401, {"message": "Refresh token revoked or expired"}

        # El refresh token aceptado se invalida antes de emitir el nuevo para
        # que un replay del token anterior falle siempre.
        token_record.revoked = True
        token_record.revoked_at = datetime.now(UTC)
        new_refresh_token = self.issue_refresh_token(user)
        access_token = self.token_manager.create_access_token(user)
        self.db.commit()
        return 200, {
            "access_token": access_token,
            "refresh_token": new_refresh_token,
            "token_type": "Bearer",
        }

    def logout(
        self,
        access_payload: dict[str, Any],
        data: LogoutRequest | RequestPayload,
    ) -> tuple[int, dict]:
        """Cierra la sesión actual y, si llega, revoca también el refresh token.

        El access token se revoca siempre usando su payload autenticado. El
        refresh token es opcional porque algunos clientes pueden cerrar sesión
        sin reenviarlo; cuando sí llega, se valida y se marca como revocado.
        """

        self.cleanup_expired_tokens()
        current_user_id = int(str(access_payload.get("sub")))
        revoke_access_token(self.db, access_payload, reason="logout", user_id=current_user_id)

        refresh_token_value = get_field(data, "refresh_token")
        if refresh_token_value is not None:
            try:
                refresh_payload = self.token_manager.decode_token(str(refresh_token_value))
            except jwt.InvalidTokenError:
                # Si el cliente envía un refresh inválido no seguimos con un
                # estado ambiguo. Se aborta la operación asociada a ese token.
                self.db.rollback()
                return 400, {"message": "Invalid refresh token provided"}

            refresh_jti = str(refresh_payload.get("jti", ""))
            refresh_token = (
                self.db.query(RefreshToken)
                .filter(RefreshToken.jti == refresh_jti, RefreshToken.user_id == current_user_id)
                .first()
            )
            if refresh_token and not refresh_token.revoked:
                refresh_token.revoked = True
                refresh_token.revoked_at = datetime.now(UTC)

        self.db.commit()
        return 200, {"message": "Logout successful"}

    def get_me(self, user: User) -> tuple[int, dict]:
        """Devuelve la representación segura del usuario autenticado."""

        return 200, {"user": user.to_dict()}

    def change_password(
        self,
        user: User,
        access_payload: dict[str, Any],
        data: ChangePasswordRequest | RequestPayload,
    ) -> tuple[int, dict]:
        """Actualiza la contraseña y corta sesiones previas.

        Este flujo fuerza una invalidación amplia:
        - cambia el hash,
        - revoca todos los refresh tokens activos del usuario,
        - y revoca el access token actual por `jti`.

        Así evitamos que credenciales emitidas antes del cambio sigan vivas.
        """

        payload = validate_payload(ChangePasswordRequest, data)
        if not user.check_password(payload.current_password):
            return 401, {"message": "Current password is incorrect"}

        user.set_password(payload.new_password, rounds=self.password_hash_rounds)
        now_utc = datetime.now(UTC)
        # Se revocan en bloque todos los refresh activos del usuario para que
        # ningún dispositivo conserve una sesión larga anterior al cambio.
        (
            self.db.query(RefreshToken)
            .filter(RefreshToken.user_id == user.id, RefreshToken.revoked.is_(False))
            .update({"revoked": True, "revoked_at": now_utc})
        )
        revoke_access_token(self.db, access_payload, reason="password_changed", user_id=user.id)
        self.db.commit()
        return 200, {"message": "Password changed successfully"}
