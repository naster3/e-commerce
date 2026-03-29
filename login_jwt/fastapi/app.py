"""App factory for native FastAPI auth service."""

from __future__ import annotations

import sys
from pathlib import Path

from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

ROOT_DIR = Path(__file__).resolve().parents[2]
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from shared.http.asgi import register_trace_middleware
from shared.runtime import should_auto_create_schema

from .config import get_settings
from .db import DatabaseManager
from .dependencies import build_token_config
from .http import LOCAL_WEB_ORIGINS, route_path
from .routers import build_router
from .security import TokenManager


def create_app(config_name: str | None = None, *, router_prefix: str = "/auth") -> FastAPI:
    settings = get_settings(config_name)
    db_manager = DatabaseManager(
        settings.SQLALCHEMY_DATABASE_URI,
        echo=getattr(settings, "SQLALCHEMY_ECHO", False),
    )
    token_manager = TokenManager(build_token_config(settings))

    app = FastAPI(title="Authentication Service", version="2.0", docs_url="/docs", redoc_url=None)
    register_trace_middleware(app, "auth-service")
    app.add_middleware(
        CORSMiddleware,
        allow_origins=LOCAL_WEB_ORIGINS,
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

    if should_auto_create_schema(
        config_name or "production",
        service_flag="AUTH_AUTO_CREATE_SCHEMA",
    ):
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
