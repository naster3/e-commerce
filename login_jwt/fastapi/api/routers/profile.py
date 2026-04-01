"""Profile and account-management routes."""

from __future__ import annotations

import logging

from fastapi import APIRouter, Depends, Request
from fastapi.responses import JSONResponse

from ...dependencies import get_auth_service, get_current_user
from ...models import User
from ...schemas import ChangePasswordRequest
from ...services import AuthService, ServiceValidationError


router = APIRouter()
logger = logging.getLogger(__name__)


@router.get("/me")
async def get_current_user_profile(
    user: User = Depends(get_current_user),
    service: AuthService = Depends(get_auth_service),
):
    """Return the canonical profile shape expected by the frontend."""

    status_code, payload = service.get_me(user)
    return JSONResponse(status_code=status_code, content=payload)


@router.post("/change-password")
async def change_password(
    request: Request,
    payload: ChangePasswordRequest,
    user: User = Depends(get_current_user),
    service: AuthService = Depends(get_auth_service),
):
    """Change password and revoke older long-lived credentials in one operation."""

    try:
        request_payload = payload.model_dump(exclude_none=True)
        status_code, response_payload = service.change_password(
            user,
            request.state.jwt_payload,
            request_payload,
        )
        return JSONResponse(status_code=status_code, content=response_payload)
    except ServiceValidationError as exc:
        return JSONResponse(
            status_code=400,
            content={"message": "Validation error", "errors": exc.errors},
        )
    except ValueError as exc:
        return JSONResponse(status_code=400, content={"message": str(exc)})
    except Exception as exc:
        service.db.rollback()
        logger.exception("Unexpected error during change-password", exc_info=exc)
        return JSONResponse(
            status_code=500,
            content={"message": "An error occurred"},
        )
