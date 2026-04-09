"""Composición HTTP principal de notification-service."""

from __future__ import annotations

import logging
import threading
from contextlib import asynccontextmanager
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Callable, Protocol

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException

from shared.http import LazyApplication
from shared.http.asgi import register_trace_middleware
from shared.runtime import isolated_service_imports
from shared.security.asgi import build_auth_dependencies

HTTP_API_ROOT = Path(__file__).resolve().parent
SERVICE_ROOT = HTTP_API_ROOT.parent
ROOT_DIR = SERVICE_ROOT.parent

SERVICE_IMPORT_ROOTS = (
    ROOT_DIR / "order-service",
    ROOT_DIR / "carrito",
    ROOT_DIR / "notification-service",
)


class NotificationSettings(Protocol):
    DEBUG: bool
    APP_ENV: str
    CORS_ORIGINS: list[str]
    HOST: str
    PORT: int


class JwtAuthRuntime(Protocol):
    auth: Any


@dataclass(frozen=True)
class NotificationRuntime:
    settings: NotificationSettings
    jwt_auth: JwtAuthRuntime
    redis_client: object
    db: object
    bootstrap_mq_runtime: Callable[..., Any]
    shutdown_mq_runtime: Callable[..., Any]
    get_logger: Callable[..., Any]
    get_notification_repo: Callable[..., Any]
    get_notification_service: Callable[..., Any]
    get_settings: Callable[..., Any]
    create_notification_router: Callable[..., Any]


def _load_runtime() -> NotificationRuntime:
    with isolated_service_imports(
        service_roots=SERVICE_IMPORT_ROOTS,
        extra_sys_paths=(ROOT_DIR, SERVICE_ROOT),
    ):
        from config.settings import settings as loaded_settings
        from http_api.routes import create_notification_router as create_notification_router_factory
        from infrastructure.auth.jwt import jwt_auth as loaded_jwt_auth
        from infrastructure.cache.redis_client import redis_client as loaded_redis_client
        from infrastructure.db.database import db as loaded_db
        from infrastructure.mq.runtime import bootstrap_mq_runtime as bootstrap_mq_runtime_fn
        from infrastructure.mq.runtime import shutdown_mq_runtime as shutdown_mq_runtime_fn
        from notification_service_container import get_logger as get_logger_factory
        from notification_service_container import get_notification_repo as get_notification_repo_factory
        from notification_service_container import get_notification_service as get_notification_service_factory
        from notification_service_container import get_settings as get_settings_factory

        return NotificationRuntime(
            settings=loaded_settings,
            jwt_auth=loaded_jwt_auth,
            redis_client=loaded_redis_client,
            db=loaded_db,
            bootstrap_mq_runtime=bootstrap_mq_runtime_fn,
            shutdown_mq_runtime=shutdown_mq_runtime_fn,
            get_logger=get_logger_factory,
            get_notification_repo=get_notification_repo_factory,
            get_notification_service=get_notification_service_factory,
            get_settings=get_settings_factory,
            create_notification_router=create_notification_router_factory,
        )


logger = logging.getLogger(__name__)
_runtime_instance: NotificationRuntime | None = None
_runtime_lock = threading.Lock()
_app_instance: FastAPI | None = None
_app_lock = threading.Lock()


def get_runtime() -> NotificationRuntime:
    global _runtime_instance

    runtime = _runtime_instance
    if runtime is not None:
        return runtime

    with _runtime_lock:
        if _runtime_instance is None:
            _runtime_instance = _load_runtime()
        runtime = _runtime_instance
        assert runtime is not None
        return runtime


def __getattr__(name: str):
    runtime = get_runtime()
    if hasattr(runtime, name):
        return getattr(runtime, name)
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")


@asynccontextmanager
async def lifespan(app: FastAPI):
    runtime = get_runtime()
    state = runtime.bootstrap_mq_runtime(
        notification_service=runtime.get_notification_service(),
        logger=logger,
        debug=runtime.settings.DEBUG,
    )
    app.state.mq_runtime = state
    try:
        yield
    finally:
        runtime.shutdown_mq_runtime(state, logger=logger)


def create_app() -> FastAPI:
    runtime = get_runtime()
    require_auth = build_auth_dependencies(
        runtime.jwt_auth.auth,
        unauthorized_message="Unauthorized",
    ).require_auth
    redis_required_for_health = runtime.settings.APP_ENV == "production"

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
        allow_origins=runtime.settings.CORS_ORIGINS,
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
        runtime.create_notification_router(
            require_auth=require_auth,
            db=runtime.db,
            redis_client=runtime.redis_client,
            redis_required_for_health=redis_required_for_health,
            get_notification_repo=lambda: runtime.get_notification_repo(),
            get_notification_service=lambda: runtime.get_notification_service(),
            get_settings=lambda: runtime.get_settings(),
            get_logger=lambda: runtime.get_logger(),
        )
    )

    @app.get("/")
    async def index():
        return {"service": "Notification Service", "version": "1.0.0", "status": "running"}

    return app


def get_app() -> FastAPI:
    global _app_instance

    app = _app_instance
    if app is not None:
        return app

    with _app_lock:
        if _app_instance is None:
            _app_instance = create_app()
        return _app_instance


app = LazyApplication(get_app)
