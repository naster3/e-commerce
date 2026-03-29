"""App factory for native FastAPI payment service."""

from __future__ import annotations

import logging
import sys
from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException

ROOT_DIR = Path(__file__).resolve().parents[4]
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from shared.http.asgi import register_trace_middleware
from shared.runtime import should_auto_create_schema

from ..config import settings
from ..utils import create_tables, init_db, setup_logging
from .lifecycle import build_lifespan, build_runtime_lifecycle
from .routers import build_router


setup_logging()
logger = logging.getLogger(__name__)
runtime_lifecycle = build_runtime_lifecycle(logger=logger)
lifespan = build_lifespan(runtime_lifecycle)


def create_app() -> FastAPI:
    init_db()
    if should_auto_create_schema(settings.ENVIRONMENT, service_flag="PAYMENT_AUTO_CREATE_SCHEMA"):
        try:
            create_tables()
            logger.info("Database tables created")
        except Exception as exc:
            logger.warning("Could not create tables: %s", exc)

    app = FastAPI(
        title="Payment Service",
        version=settings.APP_VERSION,
        docs_url="/docs",
        redoc_url=None,
        lifespan=lifespan,
    )
    register_trace_middleware(app, "payment-service")
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.CORS_ORIGINS,
        allow_credentials=False,
        allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
        allow_headers=["*"],
        expose_headers=["X-Trace-ID", "X-Service-Name"],
    )

    @app.exception_handler(StarletteHTTPException)
    async def http_exception_handler(_request: Request, exc: StarletteHTTPException):
        if isinstance(exc.detail, dict):
            return JSONResponse(status_code=exc.status_code, content=exc.detail)
        return JSONResponse(status_code=exc.status_code, content={"detail": exc.detail})

    app.include_router(build_router())
    return app
