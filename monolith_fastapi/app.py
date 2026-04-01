"""Native FastAPI gateway for the modular commerce monolith."""

from __future__ import annotations

import importlib.util
import os
import sys
import threading
import time
from contextlib import contextmanager
from dataclasses import dataclass
from types import ModuleType
from pathlib import Path
from typing import Any, Callable, Dict

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_LOCAL_CORS_ORIGINS = [
    "http://localhost:5173",
    "http://127.0.0.1:5173",
    "http://localhost:4173",
    "http://127.0.0.1:4173",
]


def _app_env(default: str = "development") -> str:
    return (
        os.getenv("APP_ENV")
        or os.getenv("ENVIRONMENT")
        or default
    ).strip().lower()


def _should_eager_service_load() -> bool:
    raw_value = os.getenv("MONOLITH_EAGER_SERVICE_LOAD")
    if raw_value is not None:
        return raw_value.strip().lower() == "true"
    return _app_env("development") == "production"


@dataclass
class ServiceMount:
    name: str
    mount_path: str
    app_factory: Callable[[], Any]
    health_path: str


@dataclass
class HealthCache:
    payload: dict[str, Any] | None = None
    expires_at: float = 0.0
    lock: threading.Lock | None = None

    def __post_init__(self) -> None:
        if self.lock is None:
            self.lock = threading.Lock()


class LazyApplication:
    def __init__(self, builder: Callable[[], FastAPI]) -> None:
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

    def __getattr__(self, item: str) -> Any:
        return getattr(self._get_app(), item)


_MISSING = object()
ISOLATED_IMPORT_ROOTS = (
    ROOT / "login_jwt",
    ROOT / "sanity_services",
    ROOT / "shooping",
    ROOT / "order-service",
    ROOT / "notification-service",
    ROOT / "payment-service",
)


def _module_origin(module: Any) -> Path | None:
    if module is None:
        return None

    module_file = getattr(module, "__file__", None)
    if module_file:
        try:
            return Path(module_file).resolve()
        except OSError:
            return None

    module_paths = getattr(module, "__path__", None)
    if module_paths:
        for module_path in module_paths:
            try:
                return Path(module_path).resolve()
            except OSError:
                continue
    return None


def _is_within(path: Path | None, root: Path) -> bool:
    if path is None:
        return False
    try:
        path.resolve().relative_to(root.resolve())
        return True
    except ValueError:
        return False


def _is_isolated_service_module(module: Any) -> bool:
    origin = _module_origin(module)
    return any(_is_within(origin, root) for root in ISOLATED_IMPORT_ROOTS)


@contextmanager
def _isolated_service_imports(service_root: Path, *, preserve_modules: set[str] | None = None):
    original_sys_path = list(sys.path)
    module_snapshot: dict[str, ModuleType | None] = {
        name: sys.modules.get(name) for name in tuple(sys.modules.keys())
    }
    preserved = set(preserve_modules or set())

    try:
        for module_name, module in tuple(sys.modules.items()):
            if module_name in preserved:
                continue
            if _is_isolated_service_module(module):
                sys.modules.pop(module_name, None)
        yield
    finally:
        sys.path[:] = original_sys_path

        for module_name in set(sys.modules).union(module_snapshot):
            if module_name in preserved:
                continue

            current_module = sys.modules.get(module_name)
            original_module = module_snapshot.get(module_name, _MISSING)
            if not _is_isolated_service_module(current_module) and not _is_isolated_service_module(original_module):
                continue

            if original_module is _MISSING:
                sys.modules.pop(module_name, None)
            elif current_module is not original_module:
                assert isinstance(original_module, ModuleType)
                sys.modules[module_name] = original_module


def _load_module_from_file(module_name: str, file_path: Path, root_dir: Path) -> Any:
    sys.path.insert(0, str(root_dir))
    try:
        spec = importlib.util.spec_from_file_location(module_name, str(file_path))
        if spec is None or spec.loader is None:
            raise RuntimeError(f"Cannot load module spec for {file_path}")
        module = importlib.util.module_from_spec(spec)
        sys.modules[module_name] = module
        spec.loader.exec_module(module)
        return module
    finally:
        if sys.path and sys.path[0] == str(root_dir):
            sys.path.pop(0)


def _load_service_app(
    *,
    module_name: str,
    file_path: Path,
    root_dir: Path,
    app_builder: Callable[[Any], Any],
) -> Any:
    with _isolated_service_imports(root_dir):
        module = _load_module_from_file(module_name, file_path, root_dir)
        return app_builder(module)


def _load_auth_app() -> Any:
    return _load_service_app(
        module_name="monolith_fastapi_auth_app_module",
        file_path=ROOT / "login_jwt" / "fastapi_app.py",
        root_dir=ROOT / "login_jwt",
        app_builder=lambda module: module.create_app("development", router_prefix=""),
    )


def _load_order_app() -> Any:
    return _load_service_app(
        module_name="monolith_fastapi_order_app_module",
        file_path=ROOT / "order-service" / "fastapi" / "app.py",
        root_dir=ROOT / "order-service",
        app_builder=lambda module: module.create_app(),
    )


def _load_notification_app() -> Any:
    return _load_service_app(
        module_name="monolith_fastapi_notification_app_module",
        file_path=ROOT / "notification-service" / "fastapi" / "app.py",
        root_dir=ROOT / "notification-service",
        app_builder=lambda module: module.create_app(),
    )


def _load_shopping_cart_app() -> Any:
    return _load_service_app(
        module_name="monolith_fastapi_shopping_cart_app_module",
        file_path=ROOT / "shooping" / "fastapi" / "app.py",
        root_dir=ROOT / "shooping",
        app_builder=lambda module: module.create_app(),
    )


def _load_payment_app() -> Any:
    return _load_service_app(
        module_name="monolith_fastapi_payment_app_module",
        file_path=ROOT / "payment-service" / "fastapi_app.py",
        root_dir=ROOT / "payment-service",
        app_builder=lambda module: module.create_app(),
    )


def _load_catalog_app() -> Any:
    service_root = ROOT / "sanity_services"
    with _isolated_service_imports(service_root):
        if str(ROOT) not in sys.path:
            sys.path.insert(0, str(ROOT))
        from sanity_services.fastapi import create_app

        return create_app()


def _build_mounts() -> Dict[str, ServiceMount]:
    return {
        "auth": ServiceMount(
            name="auth",
            mount_path="/auth",
            app_factory=_load_auth_app,
            health_path="/health",
        ),
        "catalog": ServiceMount(
            name="catalog",
            mount_path="/catalog",
            app_factory=_load_catalog_app,
            health_path="/health",
        ),
        "cart": ServiceMount(
            name="cart",
            mount_path="/cart",
            app_factory=_load_shopping_cart_app,
            health_path="/api/v1/health",
        ),
        "orders": ServiceMount(
            name="orders",
            mount_path="/orders",
            app_factory=_load_order_app,
            health_path="/api/v1/health",
        ),
        "notifications": ServiceMount(
            name="notifications",
            mount_path="/notifications",
            app_factory=_load_notification_app,
            health_path="/api/v1/health",
        ),
        "payments": ServiceMount(
            name="payments",
            mount_path="/payments",
            app_factory=_load_payment_app,
            health_path="/health",
        ),
    }


def _probe_service_health(service_app: Any, mount: ServiceMount) -> tuple[bool, int | None, str | None]:
    from fastapi.testclient import TestClient

    with TestClient(service_app) as client:
        response = client.get(mount.health_path)
    return 200 <= response.status_code < 300, response.status_code, None


def _build_health_snapshot(
    mounts: Dict[str, ServiceMount],
    loaded_apps: Dict[str, Any],
    load_errors: Dict[str, str],
    load_service: Callable[[str, ServiceMount], Any] | None = None,
) -> dict[str, Any]:
    overall_ok = True
    services: dict[str, dict[str, Any]] = {}

    for name, mount in mounts.items():
        service_app = loaded_apps.get(name)
        if service_app is None:
            if load_service is not None:
                try:
                    service_app = load_service(name, mount)
                except Exception as exc:
                    overall_ok = False
                    services[name] = {
                        "status": "down",
                        "error": load_errors.get(name, str(exc)),
                        "kind": "asgi",
                    }
                    continue
            else:
                overall_ok = False
                services[name] = {
                    "status": "down",
                    "error": load_errors.get(name, "failed to load"),
                    "kind": "asgi",
                }
                continue

        try:
            ok, status_code, _ = _probe_service_health(service_app, mount)
            overall_ok = overall_ok and ok
            services[name] = {
                "status": "up" if ok else "degraded",
                "status_code": status_code,
                "kind": "asgi",
            }
        except Exception as exc:
            overall_ok = False
            services[name] = {"status": "down", "error": str(exc), "kind": "asgi"}

    return {
        "status": "healthy" if overall_ok else "degraded",
        "services": services,
        "checked_at": time.time(),
    }


def _get_cached_health_snapshot(
    cache: HealthCache,
    mounts: Dict[str, ServiceMount],
    loaded_apps: Dict[str, Any],
    load_errors: Dict[str, str],
    ttl_seconds: float,
    load_service: Callable[[str, ServiceMount], Any] | None = None,
) -> dict[str, Any]:
    now = time.monotonic()
    if cache.payload is not None and now < cache.expires_at:
        return cache.payload

    assert cache.lock is not None
    with cache.lock:
        now = time.monotonic()
        if cache.payload is not None and now < cache.expires_at:
            return cache.payload

        payload = _build_health_snapshot(mounts, loaded_apps, load_errors, load_service)
        cache.payload = payload
        cache.expires_at = now + max(0.0, ttl_seconds)
        return payload


def create_application() -> FastAPI:
    if str(ROOT) not in sys.path:
        sys.path.insert(0, str(ROOT))

    from shared.security.secrets import validate_secret_provider_connectivity

    validate_secret_provider_connectivity()

    mounts = _build_mounts()
    loaded_apps: Dict[str, Any] = {}
    load_errors: Dict[str, str] = {}
    eager_service_load = _should_eager_service_load()
    load_lock = threading.Lock()

    def ensure_service_loaded(name: str, mount: ServiceMount) -> Any:
        service_app = loaded_apps.get(name)
        if service_app is not None:
            return service_app

        with load_lock:
            service_app = loaded_apps.get(name)
            if service_app is not None:
                return service_app

            try:
                service_app = mount.app_factory()
            except SystemExit as exc:
                error_msg = f"SystemExit: {exc}"
                load_errors[name] = error_msg
                print(f"[monolith_fastapi] failed to load {name} ({error_msg})", file=sys.stderr)
                raise RuntimeError(error_msg) from exc
            except Exception as exc:
                error_msg = str(exc)
                load_errors[name] = error_msg
                print(f"[monolith_fastapi] failed to load {name}: {error_msg}", file=sys.stderr)
                raise

            loaded_apps[name] = service_app
            load_errors.pop(name, None)
            return service_app

    if eager_service_load:
        for name, mount in mounts.items():
            try:
                ensure_service_loaded(name, mount)
            except Exception:
                continue

    strict_startup = os.getenv("MONOLITH_STRICT_STARTUP", "true").lower() == "true"
    required_services = [
        service.strip()
        for service in os.getenv(
            "MONOLITH_REQUIRED_SERVICES",
            ",".join(mounts.keys()),
        ).split(",")
        if service.strip()
    ]
    missing_required = [service for service in required_services if service not in loaded_apps]
    if strict_startup and eager_service_load and missing_required:
        missing_details = ", ".join(
            f"{service}: {load_errors.get(service, 'not loaded')}" for service in missing_required
        )
        raise RuntimeError(
            "FastAPI monolith startup failed. Missing required services -> "
            f"{missing_details}. "
            "Set MONOLITH_STRICT_STARTUP=false to allow degraded startup."
        )

    app = FastAPI(
        title="Naster Monolith Gateway (FastAPI)",
        version="1.0.0",
        docs_url="/docs",
        redoc_url=None,
    )
    health_cache_ttl_seconds = float(os.getenv("MONOLITH_HEALTH_CACHE_TTL_SECONDS", "5"))
    health_cache = HealthCache()
    app.add_middleware(
        CORSMiddleware,
        allow_origins=DEFAULT_LOCAL_CORS_ORIGINS,
        allow_origin_regex=r"https?://(localhost|127\.0\.0\.1)(:\d+)?",
        allow_credentials=False,
        allow_methods=["*"],
        allow_headers=["*"],
        expose_headers=["X-Trace-ID", "X-Service-Name"],
    )

    @app.get("/")
    async def index():
        return {
            "service": "naster-monolith-fastapi",
            "status": "running",
            "modules": {
                name: {
                    "mounted": name in loaded_apps,
                    "base_path": mount.mount_path,
                    "health_path": f"{mount.mount_path}{mount.health_path}",
                    "kind": "asgi",
                }
                for name, mount in mounts.items()
            },
        }

    @app.get("/health")
    async def health():
        payload = _get_cached_health_snapshot(
            health_cache,
            mounts,
            loaded_apps,
            load_errors,
            health_cache_ttl_seconds,
            ensure_service_loaded,
        )
        return JSONResponse(
            status_code=200 if payload["status"] == "healthy" else 503,
            content=payload,
        )

    auth_app = loaded_apps.get("auth")
    if auth_app is not None:
        # Temporary compatibility alias for stale frontend bundles still calling /auth/auth/*.
        app.mount("/auth/auth", auth_app, name="auth-legacy")
    elif not eager_service_load:
        app.mount("/auth/auth", LazyApplication(lambda: ensure_service_loaded("auth", mounts["auth"])), name="auth-legacy")

    for name, mount in mounts.items():
        service_app = loaded_apps.get(name)
        if service_app is None and not eager_service_load:
            service_app = LazyApplication(lambda name=name, mount=mount: ensure_service_loaded(name, mount))
        if service_app is None:
            continue
        app.mount(mount.mount_path, service_app, name=name)

    return app


_application_instance: FastAPI | None = None
_application_lock = threading.Lock()


def get_application() -> FastAPI:
    global _application_instance

    application = _application_instance
    if application is not None:
        return application

    with _application_lock:
        if _application_instance is None:
            _application_instance = create_application()
        return _application_instance


if os.getenv("MONOLITH_EAGER_APP_BOOTSTRAP", "true").lower() == "true":
    application = get_application()
else:
    application = LazyApplication(get_application)
