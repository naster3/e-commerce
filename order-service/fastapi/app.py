"""FastAPI version of the order service."""

from __future__ import annotations

from contextlib import asynccontextmanager
import sys
import threading
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Callable, Protocol

from fastapi import APIRouter, FastAPI, Request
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
from shared.security.asgi import require_auth_dependency, require_roles_dependency
from shared.security.core import SharedAuth

SERVICE_IMPORT_ROOTS = (
    ROOT_DIR / "order-service",
    ROOT_DIR / "shooping",
    ROOT_DIR / "notification-service",
)

OrdersRouterFactory = Callable[..., APIRouter]
SessionFactory = Callable[[], Any]
UnitOfWorkFactory = Callable[[Any], Any]
LoggerFactory = Callable[[], Any]
OrderServiceFactory = Callable[[], Any]
BackgroundBootstrap = Callable[[Any], Any]
BackgroundShutdown = Callable[[Any, Any], None]


class OrderConfig(Protocol):
    CORS_ORIGINS: list[str]


@dataclass(frozen=True)
class OrderRuntime:
    config: OrderConfig
    order_auth: SharedAuth
    create_session: SessionFactory
    create_uow: UnitOfWorkFactory
    get_logger: LoggerFactory
    get_order_service: OrderServiceFactory
    create_orders_router: OrdersRouterFactory
    bootstrap_background_workers: BackgroundBootstrap
    shutdown_background_workers: BackgroundShutdown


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
            app = self._app
            assert app is not None
            return app

    async def __call__(self, scope, receive, send) -> None:
        app = self._get_app()
        await app(scope, receive, send)

    def __getattr__(self, item: str):
        return getattr(self._get_app(), item)


def _load_runtime() -> OrderRuntime:
    with isolated_service_imports(
        service_roots=SERVICE_IMPORT_ROOTS,
        extra_sys_paths=(ROOT_DIR, SERVICE_ROOT, FASTAPI_ROOT),
    ):
        from config import get_config
        from infrastructure.auth import _auth as loaded_order_auth
        from infrastructure.runtime import bootstrap_background_workers as bootstrap_background_workers_fn
        from infrastructure.runtime import shutdown_background_workers as shutdown_background_workers_fn
        from order_fastapi_routes import create_orders_router as create_orders_router_factory
        from order_service_container import create_session as create_session_factory
        from order_service_container import create_uow as create_uow_factory
        from order_service_container import get_logger as get_logger_factory
        from order_service_container import get_order_service as get_order_service_factory

        return OrderRuntime(
            config=get_config(),
            order_auth=loaded_order_auth,
            create_session=create_session_factory,
            create_uow=create_uow_factory,
            get_logger=get_logger_factory,
            get_order_service=get_order_service_factory,
            create_orders_router=create_orders_router_factory,
            bootstrap_background_workers=bootstrap_background_workers_fn,
            shutdown_background_workers=shutdown_background_workers_fn,
        )


_runtime_instance: OrderRuntime | None = None
_runtime_lock = threading.Lock()
_app_instance: FastAPI | None = None
_app_lock = threading.Lock()


def get_runtime() -> OrderRuntime:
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
    logger = runtime.get_logger()
    state = runtime.bootstrap_background_workers(logger=logger)
    app.state.background_runtime = state
    try:
        yield
    finally:
        runtime.shutdown_background_workers(state, logger=logger)


def create_app() -> FastAPI:
    runtime = get_runtime()
    require_auth = require_auth_dependency(runtime.order_auth, unauthorized_message="Autenticacion requerida")
    require_internal_roles = require_roles_dependency(runtime.order_auth, "admin", "service")

    app = FastAPI(
        title="Order Service API",
        version="1.0.0",
        docs_url="/docs",
        redoc_url=None,
        lifespan=lifespan,
    )
    register_trace_middleware(app, "order-service")
    app.add_middleware(
        CORSMiddleware,
        allow_origins=runtime.config.CORS_ORIGINS,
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
        runtime.create_orders_router(
            require_auth=require_auth,
            require_internal_roles=require_internal_roles,
            get_order_service=lambda: runtime.get_order_service(),
            get_logger=lambda: runtime.get_logger(),
            create_session=lambda: runtime.create_session(),
            create_uow=lambda db: runtime.create_uow(db),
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


def get_app() -> FastAPI:
    global _app_instance

    app = _app_instance
    if app is not None:
        return app

    with _app_lock:
        if _app_instance is None:
            _app_instance = create_app()
        app = _app_instance
        assert app is not None
        return app


app = LazyApplication(get_app)
