"""Pydantic schemas for native FastAPI auth service."""

from __future__ import annotations

import re

from pydantic import BaseModel, EmailStr, Field, field_validator


class RegisterRequest(BaseModel):
    email: EmailStr
    username: str | None = Field(default=None, min_length=3, max_length=80)
    password: str = Field(..., min_length=8, max_length=100)
    first_name: str | None = Field(default=None, max_length=100)
    last_name: str | None = Field(default=None, max_length=100)

    @field_validator("username")
    @classmethod
    def validate_username(cls, value: str | None) -> str | None:
        if value and not re.match(r"^[a-zA-Z0-9_-]+$", value):
            raise ValueError(
                "Username can only contain letters, numbers, hyphens and underscores"
            )
        return value

    @field_validator("password")
    @classmethod
    def validate_password(cls, value: str) -> str:
        errors: list[str] = []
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
    email: EmailStr
    password: str


class ChangePasswordRequest(BaseModel):
    current_password: str
    new_password: str = Field(..., min_length=8)


class LogoutRequest(BaseModel):
    refresh_token: str | None = None
