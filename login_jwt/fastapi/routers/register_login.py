"""Register/login routes for native FastAPI auth service."""

from __future__ import annotations

from fastapi import APIRouter, Depends, Request
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session

from ..dependencies import get_db
from ..services import AuthService, ServiceValidationError


router = APIRouter()


@router.post("/register")
async def register(request: Request, db: Session = Depends(get_db)):
    try:
        data = await request.json() if request.headers.get("content-length") else {}
    except Exception:
        data = {}
    if not isinstance(data, dict) or not data:
        return JSONResponse(status_code=400, content={"message": "No data provided"})

    service = AuthService(db, request.app.state.token_manager)
    try:
        status_code, payload = service.register(data)
        return JSONResponse(status_code=status_code, content=payload)
    except ServiceValidationError as exc:
        return JSONResponse(
            status_code=400,
            content={"message": "Validation error", "errors": exc.errors},
        )
    except Exception as exc:
        db.rollback()
        return JSONResponse(
            status_code=500,
            content={"message": "An error occurred during registration", "error": str(exc)},
        )


@router.post("/login")
async def login(request: Request, db: Session = Depends(get_db)):
    try:
        data = await request.json() if request.headers.get("content-length") else {}
    except Exception:
        data = {}
    if not isinstance(data, dict) or not data:
        return JSONResponse(status_code=400, content={"message": "No data provided"})

    service = AuthService(db, request.app.state.token_manager)
    try:
        status_code, payload = service.login(data)
        return JSONResponse(status_code=status_code, content=payload)
    except ServiceValidationError as exc:
        return JSONResponse(
            status_code=400,
            content={"message": "Validation error", "errors": exc.errors},
        )
    except Exception as exc:
        db.rollback()
        return JSONResponse(
            status_code=500,
            content={"message": "An error occurred during login", "error": str(exc)},
        )
