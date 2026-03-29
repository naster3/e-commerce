"""Dependencies for native FastAPI auth service."""

from __future__ import annotations

from collections.abc import Iterator
from typing import Any

from fastapi import Request
from sqlalchemy.orm import Session

from .security import TokenConfig


def get_db(request: Request) -> Iterator[Session]:
    yield from request.app.state.db_manager.get_session()


def build_token_config(settings: Any) -> TokenConfig:
    return TokenConfig(
        secret_key=settings.JWT_SECRET_KEY,
        algorithm=settings.JWT_ALGORITHM,
        access_expires=settings.JWT_ACCESS_TOKEN_EXPIRES,
        refresh_expires=settings.JWT_REFRESH_TOKEN_EXPIRES,
    )
