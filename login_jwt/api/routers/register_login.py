"""Rutas publicas de registro e inicio de sesion.

Este router expone la entrada inicial al servicio de autenticacion:
- crear una cuenta nueva,
- validar credenciales,
- y devolver la primera pareja de access/refresh tokens.

La validacion estructural del payload la hace Pydantic antes de entrar al
handler. La logica de negocio real vive en ``AuthService``.
"""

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
    """Registrar un usuario nuevo a partir de un payload ya validado.

    El endpoint solo traduce el resultado del servicio a una respuesta HTTP.
    Si el servicio detecta errores de negocio o validacion adicional, se
    devuelven como ``400`` con el detalle de campos.
    """

    try:
        status_code, response_payload = service.register(payload)
        return JSONResponse(status_code=status_code, content=response_payload)
    except ServiceValidationError as exc:
        return JSONResponse(
            status_code=400,
            content={"message": "Validation error", "errors": exc.errors},
        )
    except Exception as exc:
        # Si falla algo inesperado despues de abrir la sesion, dejamos la
        # transaccion limpia para no contaminar la siguiente request.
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
    """Autenticar credenciales y emitir la primera pareja de tokens.

    El servicio decide si la cuenta puede iniciar sesion, aplica reglas de
    lockout si corresponde y arma la respuesta con access/refresh tokens.
    Este handler solo adapta ese resultado al contrato HTTP.
    """

    try:
        status_code, response_payload = service.login(payload)
        return JSONResponse(status_code=status_code, content=response_payload)
    except ServiceValidationError as exc:
        return JSONResponse(
            status_code=400,
            content={"message": "Validation error", "errors": exc.errors},
        )
    except Exception as exc:
        # Un error inesperado durante login tambien debe hacer rollback para no
        # dejar la sesion SQLAlchemy en estado inconsistente.
        service.db.rollback()
        logger.exception("Unexpected error during login", exc_info=exc)
        return JSONResponse(
            status_code=500,
            content={"message": "An error occurred during login"},
        )
