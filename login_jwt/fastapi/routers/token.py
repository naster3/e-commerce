"""Token lifecycle routes for native FastAPI auth service."""

from __future__ import annotations

from fastapi import APIRouter, Depends, Request
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session

from ..dependencies import get_db
from ..security import create_access_user_dependency, create_refresh_payload_dependency
from ..services import AuthService


router = APIRouter()


@router.post("/refresh")
async def refresh(request: Request, db: Session = Depends(get_db)):
    dependency = create_refresh_payload_dependency(
        request.app.state.token_manager,
        request.app.state.db_manager.get_session,
    )
    refresh_payload = await dependency(authorization=request.headers.get("Authorization"))
    service = AuthService(db, request.app.state.token_manager)
    status_code, payload = service.refresh(refresh_payload)
    return JSONResponse(status_code=status_code, content=payload)


@router.post("/logout")
async def logout(request: Request, db: Session = Depends(get_db)):
    dependency = create_access_user_dependency(
        request.app.state.token_manager,
        request.app.state.db_manager.get_session,
    )
    await dependency(request=request, authorization=request.headers.get("Authorization"))
    try:
        data = await request.json() if request.headers.get("content-length") else {}
    except Exception:
        data = {}
    if not isinstance(data, dict):
        data = {}
    service = AuthService(db, request.app.state.token_manager)
    status_code, payload = service.logout(request.state.jwt_payload, data)
    return JSONResponse(status_code=status_code, content=payload)
