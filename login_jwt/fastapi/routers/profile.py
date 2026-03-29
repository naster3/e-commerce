"""Profile routes for native FastAPI auth service."""

from __future__ import annotations

from fastapi import APIRouter, Depends, Request
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session

from ..dependencies import get_db
from ..models import User
from ..security import create_access_user_dependency
from ..services import AuthService, ServiceValidationError


router = APIRouter()


@router.get("/me")
async def get_current_user(request: Request, db: Session = Depends(get_db)):
    dependency = create_access_user_dependency(
        request.app.state.token_manager,
        request.app.state.db_manager.get_session,
    )
    await dependency(request=request, authorization=request.headers.get("Authorization"))
    user = db.get(User, int(str(request.state.jwt_payload.get("sub"))))
    if user is None:
        return JSONResponse(status_code=404, content={"message": "User not found"})
    service = AuthService(db, request.app.state.token_manager)
    status_code, payload = service.get_me(user)
    return JSONResponse(status_code=status_code, content=payload)


@router.post("/change-password")
async def change_password(request: Request, db: Session = Depends(get_db)):
    dependency = create_access_user_dependency(
        request.app.state.token_manager,
        request.app.state.db_manager.get_session,
    )
    await dependency(request=request, authorization=request.headers.get("Authorization"))
    user = db.get(User, int(str(request.state.jwt_payload.get("sub"))))
    if user is None:
        return JSONResponse(status_code=404, content={"message": "User not found"})
    try:
        data = await request.json() if request.headers.get("content-length") else {}
    except Exception:
        data = {}
    if not isinstance(data, dict) or "current_password" not in data or "new_password" not in data:
        return JSONResponse(
            status_code=400,
            content={"message": "Current and new password required"},
        )

    service = AuthService(db, request.app.state.token_manager)
    try:
        status_code, payload = service.change_password(user, request.state.jwt_payload, data)
        return JSONResponse(status_code=status_code, content=payload)
    except ServiceValidationError as exc:
        return JSONResponse(
            status_code=400,
            content={"message": "Validation error", "errors": exc.errors},
        )
    except ValueError as exc:
        return JSONResponse(status_code=400, content={"message": str(exc)})
    except Exception as exc:
        db.rollback()
        return JSONResponse(
            status_code=500,
            content={"message": "An error occurred", "error": str(exc)},
        )
