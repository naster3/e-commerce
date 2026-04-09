"""ASGI authentication helpers backed by SharedAuth."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Iterable

from fastapi import Header, HTTPException, Request, status

from .core import SharedAuth
from shared.http.asgi import generate_trace_id


@dataclass(frozen=True)
class AuthDependencyBundle:
    """Agrupa las dependencias HTTP derivadas de una instancia de auth."""

    require_auth: Any
    require_roles: Any


def extract_bearer_token(authorization: str | None) -> str | None:
    if not authorization:
        return None
    parts = authorization.split()
    if len(parts) == 2 and parts[0].lower() == "bearer":
        return parts[1]
    if len(parts) == 1:
        return parts[0]
    return None


def attach_request_auth_context(request: Request, payload: dict[str, Any], trace_id: str) -> None:
    request.state.trace_id = trace_id
    request.state.current_user = payload
    request.state.user_id = payload.get("user_id") or payload.get("sub")


def require_auth_dependency(
    auth: SharedAuth,
    *,
    unauthorized_message: str = "Autenticacion requerida",
):
    async def dependency(
        request: Request,
        authorization: str | None = Header(default=None),
    ) -> dict[str, Any]:
        trace_id = getattr(request.state, "trace_id", None) or generate_trace_id()
        token = extract_bearer_token(authorization)
        payload = auth.verify_jwt(token) if token else None
        if not payload:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail={
                    "error": "UNAUTHORIZED",
                    "message": unauthorized_message,
                    "trace_id": trace_id,
                },
            )
        attach_request_auth_context(request, payload, trace_id)
        return payload

    return dependency


def require_roles_dependency(
    auth: SharedAuth,
    *roles: str,
):
    allowed_roles = set(roles)

    async def dependency(
        request: Request,
        authorization: str | None = Header(default=None),
    ) -> dict[str, Any]:
        trace_id = getattr(request.state, "trace_id", None) or generate_trace_id()
        token = extract_bearer_token(authorization)
        payload = auth.verify_jwt(token) if token else None
        if not payload:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail={"error": "UNAUTHORIZED", "message": "Token required", "trace_id": trace_id},
            )

        user_roles = payload.get("roles", [])
        if not isinstance(user_roles, Iterable) or isinstance(user_roles, (str, bytes)):
            user_roles = []
        if not any(role in allowed_roles for role in user_roles):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail={"error": "FORBIDDEN", "message": "Insufficient permissions", "trace_id": trace_id},
            )

        attach_request_auth_context(request, payload, trace_id)
        return payload

    return dependency


def build_auth_dependencies(
    auth: SharedAuth,
    *,
    unauthorized_message: str = "Autenticacion requerida",
) -> AuthDependencyBundle:
    """Construye el conjunto comun de dependencias auth para un servicio."""

    return AuthDependencyBundle(
        require_auth=require_auth_dependency(auth, unauthorized_message=unauthorized_message),
        require_roles=lambda *roles: require_roles_dependency(auth, *roles),
    )
