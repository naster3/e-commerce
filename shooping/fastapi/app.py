"""FastAPI version of the shopping cart service."""

from __future__ import annotations

import logging
import os
import sys
from contextlib import asynccontextmanager
from datetime import UTC, datetime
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


_purge_legacy_aliases()

for path in (ROOT_DIR, SERVICE_ROOT, FASTAPI_ROOT):
    path_str = str(path)
    if path_str not in sys.path:
        sys.path.insert(0, path_str)

from shooping.infrastructure import db_config
from shooping.infrastructure.runtime import bootstrap_background_workers, shutdown_background_workers
from shared.http.asgi import register_trace_middleware
from cart_fastapi_dependencies import cart_to_response, get_cart_service, handle_error, parse_json_body, require_auth
from cart_fastapi_routes import create_cart_router


logger = logging.getLogger(__name__)
LOCAL_WEB_ORIGINS = [
    "http://localhost:5173",
    "http://127.0.0.1:5173",
    "http://localhost:4173",
    "http://127.0.0.1:4173",
]


@asynccontextmanager
async def lifespan(app: FastAPI):
    state = bootstrap_background_workers(logger=logger)
    app.state.runtime_state = state
    try:
        yield
    finally:
        shutdown_background_workers(state, logger=logger)


def create_app() -> FastAPI:
    app = FastAPI(
        title="Shopping Cart Service",
        version="1.0.0",
        docs_url="/docs",
        redoc_url=None,
        lifespan=lifespan,
    )
    register_trace_middleware(app, "cart-service")
    app.add_middleware(
        CORSMiddleware,
        allow_origins=LOCAL_WEB_ORIGINS,
        allow_credentials=False,
        allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
        allow_headers=["*"],
        expose_headers=["X-Correlation-ID", "X-Trace-ID", "X-Service-Name"],
    )

    @app.exception_handler(StarletteHTTPException)
    async def http_exception_handler(_request: Request, exc: StarletteHTTPException):
        if isinstance(exc.detail, dict):
            return JSONResponse(status_code=exc.status_code, content=exc.detail)
        return JSONResponse(status_code=exc.status_code, content={"detail": exc.detail})

    if os.getenv("APP_ENV", os.getenv("ENVIRONMENT", "production")) != "production" or os.getenv(
        "SHOPPING_AUTO_CREATE_SCHEMA",
        os.getenv("AUTO_CREATE_SCHEMA", "false"),
    ).lower() == "true":
        try:
            db_config.create_tables()
        except Exception as exc:
            logger.error("Error creating tables: %s", exc)

    app.include_router(
        create_cart_router(
            get_cart_service=get_cart_service,
            require_auth=require_auth,
            cart_to_response=cart_to_response,
            handle_error=handle_error,
            parse_json_body=parse_json_body,
        )
    )

    @app.get("/")
    async def index():
        return {
            "service": "Shopping Cart Service",
            "version": "1.0.0",
            "api_version": "v1",
            "endpoints": {
                "health": "/api/v1/health",
                "docs": "/docs",
                "carts": "/api/v1/carts",
            },
            "timestamp": datetime.now(UTC).isoformat(),
        }

    return app


app = create_app()
