"""FastAPI version of notification-service."""

from __future__ import annotations

import logging
import sys
from contextlib import asynccontextmanager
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

from config.settings import settings
from infrastructure.auth.jwt import jwt_auth
from infrastructure.cache.redis_client import redis_client
from infrastructure.db.database import db
from infrastructure.mq.runtime import bootstrap_mq_runtime, shutdown_mq_runtime
from notification_service_container import get_logger, get_notification_repo, get_notification_service, get_settings
from shared.http.asgi import register_trace_middleware
from shared.security.asgi import require_auth_dependency
from notification_fastapi_routes import create_notification_router


logger = logging.getLogger(__name__)
require_auth = require_auth_dependency(jwt_auth.auth, unauthorized_message="Unauthorized")
REDIS_REQUIRED_FOR_HEALTH = settings.APP_ENV == "production"


@asynccontextmanager
async def lifespan(app: FastAPI):
    state = bootstrap_mq_runtime(
        notification_service=get_notification_service(),
        logger=logger,
        debug=settings.DEBUG,
    )
    app.state.mq_runtime = state
    try:
        yield
    finally:
        shutdown_mq_runtime(state, logger=logger)


def create_app() -> FastAPI:
    app = FastAPI(
        title="Notification Service",
        version="1.0.0",
        docs_url="/docs",
        redoc_url=None,
        lifespan=lifespan,
    )
    register_trace_middleware(app, "notification-service")
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.CORS_ORIGINS,
        allow_credentials=False,
        allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
        allow_headers=["*"],
        expose_headers=["X-Trace-ID", "X-Service-Name"],
    )

    @app.exception_handler(StarletteHTTPException)
    async def http_exception_handler(_request: Request, exc: StarletteHTTPException):
        if isinstance(exc.detail, dict):
            return JSONResponse(status_code=exc.status_code, content=exc.detail)
        return JSONResponse(status_code=exc.status_code, content={"detail": exc.detail})

    app.include_router(
        create_notification_router(
            require_auth=require_auth,
            db=db,
            redis_client=redis_client,
            redis_required_for_health=REDIS_REQUIRED_FOR_HEALTH,
            get_notification_repo=lambda: get_notification_repo(),
            get_notification_service=lambda: get_notification_service(),
            get_settings=lambda: get_settings(),
            get_logger=lambda: get_logger(),
        )
    )

    @app.get("/")
    async def index():
        return {"service": "Notification Service", "version": "1.0.0", "status": "running"}

    return app


app = create_app()
