"""Service layer for native FastAPI auth service."""

from __future__ import annotations

from datetime import UTC, datetime
from typing import Any, TypeVar

import jwt
from pydantic import BaseModel, ValidationError
from sqlalchemy.orm import Session

from .models import RefreshToken, RevokedToken, User
from .schemas import ChangePasswordRequest, LoginRequest, LogoutRequest, RegisterRequest
from .security import TokenManager, hash_refresh_token, revoke_access_token

SchemaModel = TypeVar("SchemaModel", bound=BaseModel)
RequestPayload = dict[str, Any] | BaseModel


class ServiceValidationError(Exception):
    def __init__(self, errors: dict[str, list[str]]):
        self.errors = errors
        super().__init__("Validation error")


class AuthService:
    def __init__(self, db: Session, token_manager: TokenManager, settings: Any | None = None):
        self.db = db
        self.token_manager = token_manager
        self.settings = settings

    @property
    def password_hash_rounds(self) -> int:
        return int(getattr(self.settings, "BCRYPT_LOG_ROUNDS", 12))

    def cleanup_expired_tokens(self) -> None:
        """Delete token rows that can no longer affect auth decisions.

        This service performs opportunistic cleanup during auth flows so local
        development and test environments do not depend on a dedicated cleanup
        worker just to keep token tables under control.
        """

        now_utc = datetime.now(UTC)
        (
            self.db.query(RefreshToken)
            .filter(
                (RefreshToken.expires_at < now_utc) |
                ((RefreshToken.revoked.is_(True)) & (RefreshToken.revoked_at < now_utc))
            )
            .delete(synchronize_session=False)
        )
        (
            self.db.query(RevokedToken)
            .filter(RevokedToken.expires_at < now_utc)
            .delete(synchronize_session=False)
        )

    def issue_refresh_token(self, user: User) -> str:
        """Create and persist a refresh token using the service's canonical path.

        Login and refresh must store long-lived credentials the same way. By
        centralizing the hash + insert logic here, token rotation stays
        consistent across every code path.
        """

        refresh_token = self.token_manager.create_refresh_token(user)
        refresh_payload = self.token_manager.decode_token(refresh_token)
        self.db.add(
            RefreshToken(
                token=hash_refresh_token(refresh_token),
                user_id=user.id,
                expires_at=datetime.fromtimestamp(int(refresh_payload["exp"]), tz=UTC),
                jti=str(refresh_payload.get("jti", "")),
            )
        )
        return refresh_token

    def register(self, data: RegisterRequest | RequestPayload) -> tuple[int, dict]:
        """Create a new account after validating the request payload."""

        payload = self._validate(RegisterRequest, data)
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
        """Authenticate credentials and issue the initial access/refresh pair."""

        payload = self._validate(LoginRequest, data)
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

    def refresh(self, refresh_context: dict) -> tuple[int, dict]:
        """Rotate a refresh token into a brand-new token pair.

        Refresh tokens are intentionally single-use in this service. Once one is
        accepted, its persisted record is revoked before the next refresh token
        is created.
        """

        self.cleanup_expired_tokens()
        refresh_payload = refresh_context["payload"]
        user = self.db.get(User, int(str(refresh_payload.get("sub"))))
        if not user or not user.is_active:
            return 401, {"message": "User not found or inactive"}
        token_record = self.db.get(RefreshToken, int(refresh_context["token_record_id"]))
        if token_record is None or token_record.revoked:
            return 401, {"message": "Refresh token revoked or expired"}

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
        access_payload: dict,
        data: LogoutRequest | RequestPayload,
    ) -> tuple[int, dict]:
        """Revoke the current access token and optionally the active refresh token."""

        self.cleanup_expired_tokens()
        current_user_id = int(str(access_payload.get("sub")))
        revoke_access_token(self.db, access_payload, reason="logout", user_id=current_user_id)

        if "refresh_token" in data and data["refresh_token"] is not None:
            try:
                refresh_payload = self.token_manager.decode_token(str(data["refresh_token"]))
            except jwt.InvalidTokenError:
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
        return 200, {"user": user.to_dict()}

    def change_password(
        self,
        user: User,
        access_payload: dict,
        data: ChangePasswordRequest | RequestPayload,
    ) -> tuple[int, dict]:
        """Change password and revoke long-lived credentials minted before the change."""

        payload = self._validate(ChangePasswordRequest, data)
        if not user.check_password(payload.current_password):
            return 401, {"message": "Current password is incorrect"}

        user.set_password(payload.new_password, rounds=self.password_hash_rounds)
        now_utc = datetime.now(UTC)
        (
            self.db.query(RefreshToken)
            .filter(RefreshToken.user_id == user.id, RefreshToken.revoked.is_(False))
            .update({"revoked": True, "revoked_at": now_utc})
        )
        revoke_access_token(self.db, access_payload, reason="password_changed", user_id=user.id)
        self.db.commit()
        return 200, {"message": "Password changed successfully"}

    @staticmethod
    def _validate(
        schema: type[SchemaModel],
        data: dict[str, Any] | BaseModel,
    ) -> SchemaModel:
        """Normalize router input into a validated Pydantic model.

        Routers may pass:
        - raw dict payloads,
        - already-validated request models from FastAPI.

        Returning the target schema instance here keeps the rest of the service
        code independent from how the caller obtained the input.
        """

        if isinstance(data, BaseModel):
            if isinstance(data, schema):
                return data
            data = data.model_dump(exclude_none=True)

        try:
            return schema.model_validate(data)
        except ValidationError as exc:
            errors: dict[str, list[str]] = {}
            for item in exc.errors():
                field = str(item["loc"][-1]) if item.get("loc") else "body"
                errors.setdefault(field, []).append(item["msg"])
            raise ServiceValidationError(errors) from exc
