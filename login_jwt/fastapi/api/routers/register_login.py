"""Registration and login routes.

These handlers stay intentionally thin:
- FastAPI validates the request body up front,
- ``AuthService`` owns the business rules,
- the router only translates service outcomes into HTTP responses.
"""

from __future__ import annotations

import logging

from fastapi import APIRouter, Depends
from fastapi.responses import JSONResponse

from ...dependencies import get_auth_service
from ...schemas import LoginRequest, RegisterRequest
from ...services import AuthService, ServiceValidationError


router = APIRouter()
logger = logging.getLogger(__name__)


@router.post("/register")
async def register(
    payload: RegisterRequest,
    service: AuthService = Depends(get_auth_service),
):
    """Create a user account after schema validation has already run."""

    try:
        request_payload = payload.model_dump(exclude_none=True)
        status_code, response_payload = service.register(request_payload)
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
    """Authenticate a user and return the short-lived + long-lived token pair."""

    try:
        request_payload = payload.model_dump(exclude_none=True)
        status_code, response_payload = service.login(request_payload)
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
