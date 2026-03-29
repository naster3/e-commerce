"""FastAPI version of the order service."""

from __future__ import annotations

import sys
from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException

FASTAPI_ROOT = Path(__file__).resolve().parent
SERVICE_ROOT = FASTAPI_ROOT.parent
ROOT_DIR = SERVICE_ROOT.parent
LEGACY_NAMES_TO_PURGE = [
    "config",
    "api",
    "routes",
    "models",
    "extensions",
    "utils",
    "domain",
    "application",
    "infrastructure",
    "schemas",
    "services",
    "validators",
    "core",
]


def _purge_legacy_aliases() -> None:
    for alias in list(sys.modules.keys()):
        if not any(alias == name or alias.startswith(f"{name}.") for name in LEGACY_NAMES_TO_PURGE):
            continue
        module = sys.modules.get(alias)
        module_file = getattr(module, "__file__", "")
        if module_file and str(ROOT_DIR) in str(module_file):
            del sys.modules[alias]


def _prioritize_path(path: Path) -> None:
    path_str = str(path)
    if path_str in sys.path:
        sys.path.remove(path_str)
    sys.path.insert(0, path_str)


_purge_legacy_aliases()
_prioritize_path(ROOT_DIR)
_prioritize_path(SERVICE_ROOT)
_prioritize_path(FASTAPI_ROOT)

from config import get_config
from infrastructure.auth import _auth as order_auth
from order_service_container import create_session, create_uow, get_logger, get_order_service
from shared.http.asgi import register_trace_middleware
from shared.security.asgi import require_auth_dependency, require_roles_dependency
from order_fastapi_routes import create_orders_router


config = get_config()
require_auth = require_auth_dependency(order_auth, unauthorized_message="Autenticacion requerida")
require_internal_roles = require_roles_dependency(order_auth, "admin", "service")


def create_app() -> FastAPI:
    app = FastAPI(
        title="Order Service API",
        version="1.0.0",
        docs_url="/docs",
        redoc_url=None,
    )
    register_trace_middleware(app, "order-service")
    app.add_middleware(
        CORSMiddleware,
        allow_origins=config.CORS_ORIGINS,
        allow_credentials=False,
        allow_methods=["GET", "POST", "OPTIONS"],
        allow_headers=["*"],
        expose_headers=["X-Trace-ID", "X-Service-Name", "X-Total-Count"],
    )

    @app.exception_handler(StarletteHTTPException)
    async def http_exception_handler(_request: Request, exc: StarletteHTTPException):
        if isinstance(exc.detail, dict):
            return JSONResponse(status_code=exc.status_code, content=exc.detail)
        return JSONResponse(status_code=exc.status_code, content={"detail": exc.detail})

    app.include_router(
        create_orders_router(
            require_auth=require_auth,
            require_internal_roles=require_internal_roles,
            get_order_service=lambda: get_order_service(),
            get_logger=lambda: get_logger(),
            create_session=lambda: create_session(),
            create_uow=lambda db: create_uow(db),
        )
    )

    @app.get("/api/v1/health")
    async def health_check():
        return {"status": "healthy", "service": "order-service", "version": "1.0.0"}

    @app.get("/")
    async def root():
        return {
            "service": "Order Service API",
            "version": "1.0.0",
            "endpoints": {
                "health": "/api/v1/health",
                "orders": "/api/v1/orders",
                "docs": "/docs",
            },
        }

    return app


app = create_app()
