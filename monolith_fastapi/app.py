"""Native FastAPI gateway for the modular commerce monolith."""

from __future__ import annotations

import importlib.util
import os
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Callable, Dict

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_LOCAL_CORS_ORIGINS = [
    "http://localhost:5173",
    "http://127.0.0.1:5173",
    "http://localhost:4173",
    "http://127.0.0.1:4173",
]


@dataclass
class ServiceMount:
    name: str
    mount_path: str
    app_factory: Callable[[], Any]
    health_path: str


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


def _load_auth_app() -> Any:
    module = _load_module_from_file(
        "monolith_fastapi_auth_app_module",
        ROOT / "login_jwt" / "fastapi_app.py",
        ROOT / "login_jwt",
    )
    return module.create_app("development", router_prefix="")


def _load_order_app() -> Any:
    if str(ROOT) not in sys.path:
        sys.path.insert(0, str(ROOT))
    module = _load_module_from_file(
        "monolith_fastapi_order_app_module",
        ROOT / "order-service" / "fastapi" / "app.py",
        ROOT / "order-service",
    )
    return module.create_app()


def _load_notification_app() -> Any:
    module = _load_module_from_file(
        "monolith_fastapi_notification_app_module",
        ROOT / "notification-service" / "fastapi" / "app.py",
        ROOT / "notification-service",
    )
    return module.create_app()


def _load_shopping_cart_app() -> Any:
    if str(ROOT) not in sys.path:
        sys.path.insert(0, str(ROOT))
    module = _load_module_from_file(
        "monolith_fastapi_shopping_cart_app_module",
        ROOT / "shooping" / "fastapi" / "app.py",
        ROOT / "shooping",
    )
    return module.create_app()


def _load_payment_app() -> Any:
    module = _load_module_from_file(
        "monolith_fastapi_payment_app_module",
        ROOT / "payment-service" / "fastapi_app.py",
        ROOT / "payment-service",
    )
    return module.create_app()


def _load_catalog_app() -> Any:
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


def create_application() -> FastAPI:
    if str(ROOT) not in sys.path:
        sys.path.insert(0, str(ROOT))

    from shared.security.secrets import validate_secret_provider_connectivity

    validate_secret_provider_connectivity()

    mounts = _build_mounts()
    loaded_apps: Dict[str, Any] = {}
    load_errors: Dict[str, str] = {}

    for name, mount in mounts.items():
        try:
            loaded_apps[name] = mount.app_factory()
        except SystemExit as exc:
            error_msg = f"SystemExit: {exc}"
            load_errors[name] = error_msg
            print(f"[monolith_fastapi] failed to load {name} ({error_msg})", file=sys.stderr)
        except Exception as exc:
            error_msg = str(exc)
            load_errors[name] = error_msg
            print(f"[monolith_fastapi] failed to load {name}: {error_msg}", file=sys.stderr)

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
    if strict_startup and missing_required:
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
        overall_ok = True
        services: dict[str, dict[str, Any]] = {}

        for name, mount in mounts.items():
            service_app = loaded_apps.get(name)
            if service_app is None:
                overall_ok = False
                services[name] = {"status": "down", "error": "failed to load"}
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
        }

    auth_app = loaded_apps.get("auth")
    if auth_app is not None:
        # Temporary compatibility alias for stale frontend bundles still calling /auth/auth/*.
        app.mount("/auth/auth", auth_app, name="auth-legacy")

    for name, mount in mounts.items():
        service_app = loaded_apps.get(name)
        if service_app is None:
            continue
        app.mount(mount.mount_path, service_app, name=name)

    return app


application = create_application()
