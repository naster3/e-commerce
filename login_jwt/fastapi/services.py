"""Service layer for native FastAPI auth service."""

from __future__ import annotations

from datetime import UTC, datetime

import jwt
from pydantic import ValidationError
from sqlalchemy.orm import Session

from .models import RefreshToken, User
from .schemas import ChangePasswordRequest, LoginRequest, RegisterRequest
from .security import TokenManager, revoke_access_token


class ServiceValidationError(Exception):
    def __init__(self, errors: dict[str, list[str]]):
        self.errors = errors
        super().__init__("Validation error")


class AuthService:
    def __init__(self, db: Session, token_manager: TokenManager):
        self.db = db
        self.token_manager = token_manager

    def register(self, data: dict) -> tuple[int, dict]:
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
        user.set_password(payload.password)
        self.db.add(user)
        self.db.commit()
        self.db.refresh(user)
        return 201, {"message": "User registered successfully", "user": user.to_dict()}

    def login(self, data: dict) -> tuple[int, dict]:
        payload = self._validate(LoginRequest, data)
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
        refresh_token = self.token_manager.create_refresh_token(user)
        refresh_payload = self.token_manager.decode_token(refresh_token)
        self.db.add(
            RefreshToken(
                token=refresh_token,
                user_id=user.id,
                expires_at=datetime.fromtimestamp(int(refresh_payload["exp"]), tz=UTC),
                jti=str(refresh_payload.get("jti", "")),
            )
        )
        self.db.commit()
        return 200, {
            "message": "Login successful",
            "access_token": access_token,
            "refresh_token": refresh_token,
            "token_type": "Bearer",
            "user": user.to_dict(),
        }

    def refresh(self, refresh_payload: dict) -> tuple[int, dict]:
        user = self.db.get(User, int(str(refresh_payload.get("sub"))))
        if not user or not user.is_active:
            return 401, {"message": "User not found or inactive"}
        return 200, {
            "access_token": self.token_manager.create_access_token(user),
            "token_type": "Bearer",
        }

    def logout(self, access_payload: dict, data: dict) -> tuple[int, dict]:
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

    def change_password(self, user: User, access_payload: dict, data: dict) -> tuple[int, dict]:
        payload = self._validate(ChangePasswordRequest, data)
        if not user.check_password(payload.current_password):
            return 401, {"message": "Current password is incorrect"}

        user.set_password(payload.new_password)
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
    def _validate(schema, data: dict):
        try:
            return schema.model_validate(data)
        except ValidationError as exc:
            errors: dict[str, list[str]] = {}
            for item in exc.errors():
                field = str(item["loc"][-1]) if item.get("loc") else "body"
                errors.setdefault(field, []).append(item["msg"])
            raise ServiceValidationError(errors) from exc
