"""Token lifecycle routes."""

from __future__ import annotations

from fastapi import APIRouter, Body, Depends, Request
from fastapi.responses import JSONResponse

from login_jwt.api.dependencies import get_auth_service, get_current_user, get_refresh_payload
from login_jwt.application import AuthService
from login_jwt.application.requests import LogoutRequest
from login_jwt.persistence.models import User

router = APIRouter()


@router.post("/refresh")
async def refresh(
    refresh_payload: dict = Depends(get_refresh_payload),
    service: AuthService = Depends(get_auth_service),
):
    status_code, payload = service.refresh(refresh_payload)
    return JSONResponse(status_code=status_code, content=payload)


@router.post("/logout")
async def logout(
    request: Request,
    payload: LogoutRequest | None = Body(default=None),
    _current_user: User = Depends(get_current_user),
    service: AuthService = Depends(get_auth_service),
):
    """Revoke the access token in use and optionally the current refresh token."""

    status_code, response_payload = service.logout(
        request.state.jwt_payload,
        payload or {},
    )
    return JSONResponse(status_code=status_code, content=response_payload)
