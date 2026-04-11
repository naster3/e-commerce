"""Dependencias por request para la capa HTTP del servicio auth.

Este modulo conecta FastAPI con la capa de aplicacion:
- abre una sesion SQLAlchemy por request,
- expone ``AuthService`` con esa sesion,
- y construye las dependencias de seguridad para access y refresh tokens.

La idea es que los routers no tengan que saber como se obtiene la sesion ni
como vive el estado compartido dentro de ``app.state``.
"""

from __future__ import annotations

from collections.abc import Iterator
from typing import Any

from fastapi import Depends, Header, Request
from sqlalchemy.orm import Session

from login_jwt.application import AuthService
from login_jwt.persistence.models import User
from login_jwt.security import (
    TokenConfig,
    create_access_user_dependency,
    create_refresh_payload_dependency,
)


def get_db(request: Request) -> Iterator[Session]:
    """Exponer una sesion SQLAlchemy por request.

    Guardamos la sesion tambien en ``request.state`` para que otras partes del
    stack puedan inspeccionarla o reutilizarla durante la misma request sin
    volver a abrir otra conexion.
    """

    session = None
    for session in request.app.state.db_manager.get_session():
        request.state.db_session = session
        try:
            yield session
        finally:
            # Limpiamos la referencia al terminar para no dejar estado colgado
            # entre middlewares, handlers o tests.
            request.state.db_session = None


def build_token_config(settings: Any) -> TokenConfig:
    """Traducir settings al contrato simple que usa el token manager.

    Esto evita acoplar ``TokenManager`` a un objeto de configuracion grande del
    framework y deja claro cuales campos de settings le importan de verdad.
    """

    return TokenConfig(
        secret_key=settings.JWT_SECRET_KEY,
        algorithm=settings.JWT_ALGORITHM,
        access_expires=settings.JWT_ACCESS_TOKEN_EXPIRES,
        refresh_expires=settings.JWT_REFRESH_TOKEN_EXPIRES,
    )


def get_auth_service(request: Request, db: Session = Depends(get_db)) -> AuthService:
    """Construir ``AuthService`` con la sesion de la request y estado de app.

    ``token_manager`` y ``settings`` viven en ``request.app.state`` porque son
    dependencias compartidas del servicio completas ya inicializadas al arrancar
    la aplicacion.
    """

    return AuthService(
        db,
        request.app.state.token_manager,
        settings=request.app.state.settings,
    )


async def get_current_user(
    request: Request,
    db: Session = Depends(get_db),
    authorization: str | None = Header(default=None),
) -> User:
    """Resolver el usuario autenticado a partir del access token.

    La dependencia real se crea con una factory compartida para mantener la
    logica de seguridad fuera del borde HTTP. Aqui solo la conectamos con el
    ``token_manager`` y la factoria de sesiones del app actual.
    """

    dependency = create_access_user_dependency(
        request.app.state.token_manager,
        request.app.state.db_manager.get_session,
    )
    return await dependency(request=request, authorization=authorization, db=db)


async def get_refresh_payload(
    request: Request,
    db: Session = Depends(get_db),
    authorization: str | None = Header(default=None),
) -> dict[str, Any]:
    """Resolver y validar el payload del refresh token actual.

    El resultado no es un ``User`` sino el conjunto de claims del token, porque
    el flujo de refresh necesita revisar ``jti``, expiracion y persistencia
    antes de decidir si rota o rechaza el token.
    """

    dependency = create_refresh_payload_dependency(
        request.app.state.token_manager,
        request.app.state.db_manager.get_session,
    )
    return await dependency(authorization=authorization, db=db)
