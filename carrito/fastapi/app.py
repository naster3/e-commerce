"""FastAPI version of the shopping cart service."""

from __future__ import annotations

import logging
import os
from contextlib import asynccontextmanager
from datetime import UTC, datetime

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException

from shared.http import LazyApplication, resolve_cors_origins
from carrito.infrastructure import db_config
from carrito.infrastructure.runtime import bootstrap_background_workers, shutdown_background_workers
from carrito.fastapi.dependencies import (
    cart_to_response,
    get_cart_service,
    handle_error,
    parse_json_body,
    require_auth,
)
from carrito.fastapi.routes import create_cart_router
from shared.http.asgi import register_trace_middleware


logger = logging.getLogger(__name__)
DEFAULT_LOCAL_CORS_ORIGINS = [
    "http://localhost:5173",
    "http://127.0.0.1:5173",
    "http://localhost:4173",
    "http://127.0.0.1:4173",
]


def _cors_origins() -> list[str]:
    raw_origins = os.getenv("CORS_ORIGINS", "").strip()
    return resolve_cors_origins(raw_origins, default=DEFAULT_LOCAL_CORS_ORIGINS)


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
        allow_origins=_cors_origins(),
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


app = LazyApplication(create_app)
