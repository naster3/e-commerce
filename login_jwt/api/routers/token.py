"""Rutas del ciclo de vida de tokens.

Este router agrupa las operaciones que trabajan sobre tokens ya emitidos:
- rotar un refresh token por una pareja nueva,
- y cerrar sesion revocando el access token actual y, si aplica, el refresh.

La logica de seguridad sigue viviendo en ``AuthService`` y en las dependencias
de autenticacion; aqui solo se adapta al contrato HTTP.
"""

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
    """Rotar un refresh token valido por una nueva pareja de tokens.

    La dependencia ``get_refresh_payload`` ya valida firma, expiracion y tipo
    de token antes de llegar aqui. El servicio termina de verificar la
    persistencia del refresh y aplica la regla de un solo uso.
    """

    status_code, payload = service.refresh(refresh_payload)
    return JSONResponse(status_code=status_code, content=payload)


@router.post("/logout")
async def logout(
    request: Request,
    payload: LogoutRequest | None = Body(default=None),
    _current_user: User = Depends(get_current_user),
    service: AuthService = Depends(get_auth_service),
):
    """Cerrar sesion revocando el access token actual.

    Si el cliente envia tambien el refresh token actual, el servicio lo marca
    como revocado para impedir que vuelva a rotarse. La dependencia de usuario
    protege la ruta y garantiza que ya existe un access token valido en uso.
    """

    # ``request.state.jwt_payload`` viene de la dependencia auth compartida y
    # contiene el token exacto que se uso para autenticar esta request.
    status_code, response_payload = service.logout(
        request.state.jwt_payload,
        # El payload del body es opcional para permitir logout solo de access
        # token o logout completo con refresh token actual.
        payload or {},
    )
    return JSONResponse(status_code=status_code, content=response_payload)
