"""Registration and login routes."""

from __future__ import annotations

import logging

from fastapi import APIRouter, Depends
from fastapi.responses import JSONResponse

from login_jwt.api.dependencies import get_auth_service
from login_jwt.application import AuthService, ServiceValidationError
from login_jwt.application.requests import LoginRequest, RegisterRequest

router = APIRouter()
logger = logging.getLogger(__name__)


@router.post("/register")
async def register(
    payload: RegisterRequest,
    service: AuthService = Depends(get_auth_service),
):
    """Create an account from a validated request model."""

    try:
        status_code, response_payload = service.register(payload)
        return JSONResponse(status_code=status_code, content=response_payload)
    except ServiceValidationError as exc:
        return JSONResponse(
            status_code=400,
            content={"message": "Validation error", "errors": exc.errors},
        )
    except Exception as exc:
        service.db.rollback()
        logger.exception("Unexpected error during register", exc_info=exc)
        return JSONResponse(
            status_code=500,
            content={"message": "An error occurred during registration"},
        )


@router.post("/login")
async def login(
    payload: LoginRequest,
    service: AuthService = Depends(get_auth_service),
):
    """Authenticate credentials and issue the initial token pair."""

    try:
        status_code, response_payload = service.login(payload)
        return JSONResponse(status_code=status_code, content=response_payload)
    except ServiceValidationError as exc:
        return JSONResponse(
            status_code=400,
            content={"message": "Validation error", "errors": exc.errors},
        )
    except Exception as exc:
        service.db.rollback()
        logger.exception("Unexpected error during login", exc_info=exc)
        return JSONResponse(
            status_code=500,
            content={"message": "An error occurred during login"},
        )
