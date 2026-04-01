"""Dependencies for native FastAPI auth service."""

from __future__ import annotations

from collections.abc import Iterator
from typing import Any

from fastapi import Depends, Header, Request
from sqlalchemy.orm import Session

from .models import User
from .security import (
    TokenConfig,
    create_access_user_dependency,
    create_refresh_payload_dependency,
)
from .services import AuthService


def get_db(request: Request) -> Iterator[Session]:
    """Expose one SQLAlchemy session per request and mirror it on ``request.state``.

    Storing the session on the request is not required for normal dependency
    injection, but it helps debugging and keeps symmetry with the auth payload
    stored by the token dependencies.
    """

    session = None
    for session in request.app.state.db_manager.get_session():
        request.state.db_session = session
        try:
            yield session
        finally:
            request.state.db_session = None


def build_token_config(settings: Any) -> TokenConfig:
    """Translate config settings into the token manager's small runtime contract."""

    return TokenConfig(
        secret_key=settings.JWT_SECRET_KEY,
        algorithm=settings.JWT_ALGORITHM,
        access_expires=settings.JWT_ACCESS_TOKEN_EXPIRES,
        refresh_expires=settings.JWT_REFRESH_TOKEN_EXPIRES,
    )


def get_auth_service(request: Request, db: Session = Depends(get_db)) -> AuthService:
    """Build ``AuthService`` with request-scoped DB access and app-scoped token config."""

    return AuthService(
        db,
        request.app.state.token_manager,
        settings=request.app.state.settings,
    )


async def get_current_user(
    request: Request,
    db: Session = Depends(get_db),
    authorization: str | None = Header(default=None),
) -> User:
    """Resolve the current access token into the active user for protected routes."""

    dependency = create_access_user_dependency(
        request.app.state.token_manager,
        request.app.state.db_manager.get_session,
    )
    return await dependency(request=request, authorization=authorization, db=db)


async def get_refresh_payload(
    request: Request,
    db: Session = Depends(get_db),
    authorization: str | None = Header(default=None),
) -> dict[str, Any]:
    """Resolve and verify the refresh-token context used by ``/auth/refresh``."""

    dependency = create_refresh_payload_dependency(
        request.app.state.token_manager,
        request.app.state.db_manager.get_session,
    )
    return await dependency(authorization=authorization, db=db)
