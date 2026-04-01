"""Token lifecycle routes.

These endpoints are where the HTTP layer meets token rotation policy:
- ``refresh`` consumes a valid refresh token and rotates it,
- ``logout`` revokes the current access token and optionally the active refresh
  token provided by the client.
"""

from __future__ import annotations

from fastapi import APIRouter, Body, Depends, Request
from fastapi.responses import JSONResponse

from ...dependencies import get_auth_service, get_current_user, get_refresh_payload
from ...models import User
from ...schemas import LogoutRequest
from ...services import AuthService


router = APIRouter()


@router.post("/refresh")
async def refresh(
    refresh_payload: dict = Depends(get_refresh_payload),
    service: AuthService = Depends(get_auth_service),
):
    """Rotate a valid refresh token into a new access/refresh pair."""

    status_code, payload = service.refresh(refresh_payload)
    return JSONResponse(status_code=status_code, content=payload)


@router.post("/logout")
async def logout(
    request: Request,
    payload: LogoutRequest | None = Body(default=None),
    _current_user: User = Depends(get_current_user),
    service: AuthService = Depends(get_auth_service),
):
    """Invalidate the current session materials known by the backend."""

    request_payload = payload.model_dump(exclude_none=True) if payload is not None else {}
    status_code, response_payload = service.logout(request.state.jwt_payload, request_payload)
    return JSONResponse(status_code=status_code, content=response_payload)
