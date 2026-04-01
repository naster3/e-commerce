"""FastAPI version of notification-service."""

from __future__ import annotations

import logging
import sys
import threading
from contextlib import asynccontextmanager
from dataclasses import dataclass
from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException

FASTAPI_ROOT = Path(__file__).resolve().parent
SERVICE_ROOT = FASTAPI_ROOT.parent
ROOT_DIR = SERVICE_ROOT.parent

if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from shared.http.asgi import register_trace_middleware
from shared.runtime import isolated_service_imports
from shared.security.asgi import require_auth_dependency

SERVICE_IMPORT_ROOTS = (
    ROOT_DIR / "order-service",
    ROOT_DIR / "shooping",
    ROOT_DIR / "notification-service",
)


@dataclass(frozen=True)
class NotificationRuntime:
    settings: object
    jwt_auth: object
    redis_client: object
    db: object
    bootstrap_mq_runtime: object
    shutdown_mq_runtime: object
    get_logger: object
    get_notification_repo: object
    get_notification_service: object
    get_settings: object
    create_notification_router: object


class LazyApplication:
    def __init__(self, builder):
        self._builder = builder
        self._app: FastAPI | None = None
        self._lock = threading.Lock()

    def _get_app(self) -> FastAPI:
        app = self._app
        if app is not None:
            return app

        with self._lock:
            if self._app is None:
                self._app = self._builder()
            return self._app

    async def __call__(self, scope, receive, send) -> None:
        app = self._get_app()
        await app(scope, receive, send)

    def __getattr__(self, item: str):
        return getattr(self._get_app(), item)


def _load_runtime() -> NotificationRuntime:
    with isolated_service_imports(
        service_roots=SERVICE_IMPORT_ROOTS,
        extra_sys_paths=(ROOT_DIR, SERVICE_ROOT, FASTAPI_ROOT),
    ):
        from config.settings import settings as loaded_settings
        from infrastructure.auth.jwt import jwt_auth as loaded_jwt_auth
        from infrastructure.cache.redis_client import redis_client as loaded_redis_client
        from infrastructure.db.database import db as loaded_db
        from infrastructure.mq.runtime import bootstrap_mq_runtime as bootstrap_mq_runtime_fn
        from infrastructure.mq.runtime import shutdown_mq_runtime as shutdown_mq_runtime_fn
        from notification_fastapi_routes import create_notification_router as create_notification_router_factory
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
        return _runtime_instance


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
    require_auth = require_auth_dependency(runtime.jwt_auth.auth, unauthorized_message="Unauthorized")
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
