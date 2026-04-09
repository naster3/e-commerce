"""Rutas protegidas de perfil y manejo de cuenta.

Este router agrupa endpoints que solo tienen sentido para un usuario ya
autenticado:
- consultar su perfil actual,
- cambiar su contraseña,
- y, como consecuencia, invalidar credenciales emitidas antes del cambio.

La intención es mantener aquí únicamente operaciones sobre la cuenta del
usuario autenticado, separadas de las rutas públicas de login y registro.
"""

from __future__ import annotations

import logging

from fastapi import APIRouter, Depends, Request
from fastapi.responses import JSONResponse

from login_jwt.api.dependencies import get_auth_service, get_current_user
from login_jwt.application import AuthService, ServiceValidationError
from login_jwt.application.requests import ChangePasswordRequest
from login_jwt.persistence.models import User

router = APIRouter()
logger = logging.getLogger(__name__)


@router.get("/me")
async def get_current_user_profile(
    user: User = Depends(get_current_user),
    service: AuthService = Depends(get_auth_service),
):
    """Devuelve la vista actual del usuario autenticado.

    `get_current_user` resuelve la identidad desde el access token y la base de
    datos. El router no reconstruye nada por su cuenta: delega la forma de la
    respuesta al servicio para mantener el contrato en una sola capa.
    """

    status_code, payload = service.get_me(user)
    return JSONResponse(status_code=status_code, content=payload)


@router.post("/change-password")
async def change_password(
    request: Request,
    payload: ChangePasswordRequest,
    user: User = Depends(get_current_user),
    service: AuthService = Depends(get_auth_service),
):
    """Cambia la contraseña y revoca la sesión vigente.

    Esta ruta necesita dos piezas distintas del contexto autenticado:
    - `user`: la entidad actual cargada desde la base de datos,
    - `request.state.jwt_payload`: el payload del access token que autorizó la
      petición.

    El servicio usa ambos datos para:
    - validar la contraseña actual,
    - escribir el nuevo hash,
    - revocar refresh tokens activos,
    - y anular el token de acceso que llega con esta solicitud.
    """

    try:
        # `jwt_payload` lo adjuntan las dependencias de seguridad durante la
        # autenticación del request. Aquí se reutiliza para saber exactamente
        # qué token debe quedar revocado después del cambio de contraseña.
        status_code, response_payload = service.change_password(
            user,
            request.state.jwt_payload,
            payload,
        )
        return JSONResponse(status_code=status_code, content=response_payload)
    except ServiceValidationError as exc:
        # Error de validación de negocio: por ejemplo, contraseña actual
        # incorrecta o nueva contraseña que no cumple reglas del servicio.
        return JSONResponse(
            status_code=400,
            content={"message": "Validation error", "errors": exc.errors},
        )
    except ValueError as exc:
        # `ValueError` cubre validaciones simples expresadas como mensaje único.
        return JSONResponse(status_code=400, content={"message": str(exc)})
    except Exception as exc:
        # Ante un error inesperado hacemos rollback explícito para no dejar la
        # sesión SQLAlchemy en estado sucio antes de que FastAPI cierre el
        # request.
        service.db.rollback()
        logger.exception("Unexpected error during change-password", exc_info=exc)
        return JSONResponse(
            status_code=500,
            content={"message": "An error occurred"},
        )
