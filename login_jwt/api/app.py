"""FastAPI composition for ``login_jwt``."""

from __future__ import annotations

import sys
from pathlib import Path
from typing import Callable

from fastapi import FastAPI, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

ROOT_DIR = Path(__file__).resolve().parents[2]
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from shared.http.asgi import register_trace_middleware
from shared.runtime import should_auto_create_schema

from login_jwt.config.settings import get_config as get_settings
from login_jwt.persistence.db import DatabaseManager
from login_jwt.security import TokenManager

from .dependencies import build_token_config
from .http import route_path
from .routers import build_router


def create_app(
    config_name: str | None = None,
    *,
    router_prefix: str = "/auth",
    settings_resolver: Callable[[str | None], object] | None = None,
) -> FastAPI:
    """Compose the FastAPI app using the resolved auth settings."""

    if settings_resolver is None:
        settings_resolver = get_settings
    settings = settings_resolver(config_name)
    resolved_env = getattr(settings, "ENV_NAME", config_name or "production")
    db_manager = DatabaseManager(
        settings.SQLALCHEMY_DATABASE_URI,
        echo=getattr(settings, "SQLALCHEMY_ECHO", False),
    )
    token_manager = TokenManager(build_token_config(settings))

    app = FastAPI(title="Authentication Service", version="2.0", docs_url="/docs", redoc_url=None)
    register_trace_middleware(app, "auth-service")
    app.add_middleware(
        CORSMiddleware,
        allow_origins=getattr(settings, "CORS_ORIGINS", []),
        allow_credentials=False,
        allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
        allow_headers=["Content-Type", "Authorization", "X-Correlation-ID", "Idempotency-Key"],
        expose_headers=["X-Trace-ID", "X-Service-Name"],
    )

    app.state.settings = settings
    app.state.db_manager = db_manager
    app.state.token_manager = token_manager

    @app.exception_handler(HTTPException)
    async def http_exception_handler(_request: Request, exc: HTTPException):
        if isinstance(exc.detail, dict):
            return JSONResponse(status_code=exc.status_code, content=exc.detail)
        return JSONResponse(status_code=exc.status_code, content={"message": str(exc.detail)})

    @app.exception_handler(RequestValidationError)
    async def request_validation_exception_handler(_request: Request, exc: RequestValidationError):
        errors: dict[str, list[str]] = {}
        for error in exc.errors():
            location = error.get("loc", ())
            field = str(location[-1]) if location else "body"
            errors.setdefault(field, []).append(str(error.get("msg", "Invalid value")))
        return JSONResponse(
            status_code=400,
            content={"message": "Validation error", "errors": errors},
        )

    if should_auto_create_schema(resolved_env, service_flag="AUTH_AUTO_CREATE_SCHEMA"):
        db_manager.create_all()

    app.include_router(build_router(prefix=router_prefix))

    @app.get("/health")
    async def health_check():
        return {"status": "healthy", "service": "Authentication Microservice", "version": "2.0"}

    @app.get("/")
    async def index():
        return {
            "message": "Authentication Microservice with JWT",
            "version": "2.0",
            "service": "auth-service",
            "endpoints": {
                "register": f"POST {route_path(router_prefix, '/register')}",
                "login": f"POST {route_path(router_prefix, '/login')}",
                "refresh": f"POST {route_path(router_prefix, '/refresh')}",
                "logout": f"POST {route_path(router_prefix, '/logout')}",
                "me": f"GET {route_path(router_prefix, '/me')}",
                "change_password": f"POST {route_path(router_prefix, '/change-password')}",
                "health": "GET /health",
            },
            "documentation": "/docs",
        }

    return app
