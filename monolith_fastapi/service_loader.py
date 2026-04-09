"""Service loading helpers for the monolith FastAPI gateway."""

from __future__ import annotations

import importlib.util
import sys
import threading
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Callable

from fastapi import FastAPI

from shared.runtime import isolated_service_imports

from .config import auth_env

ROOT = Path(__file__).resolve().parent.parent
ISOLATED_IMPORT_ROOTS = (
    ROOT / "login_jwt",
    ROOT / "sanity_services",
    ROOT / "shooping",
    ROOT / "order-service",
    ROOT / "notification-service",
    ROOT / "payment-service",
)


@dataclass
class ServiceMount:
    name: str
    mount_path: str
    app_factory: Callable[[], Any]
    health_path: str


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


def load_module_from_file(module_name: str, file_path: Path, root_dir: Path) -> Any:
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


def load_service_app(
    *,
    module_name: str,
    file_path: Path,
    root_dir: Path,
    app_builder: Callable[[Any], Any],
) -> Any:
    with isolated_service_imports(
        service_roots=ISOLATED_IMPORT_ROOTS,
        extra_sys_paths=(root_dir,),
    ):
        module = load_module_from_file(module_name, file_path, root_dir)
        return app_builder(module)


def load_auth_app() -> Any:
    return load_service_app(
        module_name="monolith_fastapi_auth_app_module",
        file_path=ROOT / "login_jwt" / "fastapi_app.py",
        root_dir=ROOT / "login_jwt",
        app_builder=lambda module: module.create_app(auth_env(), router_prefix=""),
    )


def load_order_app() -> Any:
    return load_service_app(
        module_name="monolith_fastapi_order_app_module",
        file_path=ROOT / "order-service" / "fastapi" / "app.py",
        root_dir=ROOT / "order-service",
        app_builder=lambda module: module.create_app(),
    )


def load_notification_app() -> Any:
    return load_service_app(
        module_name="monolith_fastapi_notification_app_module",
        file_path=ROOT / "notification-service" / "fastapi" / "app.py",
        root_dir=ROOT / "notification-service",
        app_builder=lambda module: module.create_app(),
    )


def load_shopping_cart_app() -> Any:
    return load_service_app(
        module_name="monolith_fastapi_shopping_cart_app_module",
        file_path=ROOT / "shooping" / "fastapi" / "app.py",
        root_dir=ROOT / "shooping",
        app_builder=lambda module: module.create_app(),
    )


def load_payment_app() -> Any:
    return load_service_app(
        module_name="monolith_fastapi_payment_app_module",
        file_path=ROOT / "payment-service" / "fastapi_app.py",
        root_dir=ROOT / "payment-service",
        app_builder=lambda module: module.create_app(),
    )


def load_catalog_app() -> Any:
    service_root = ROOT / "sanity_services"
    with isolated_service_imports(
        service_roots=ISOLATED_IMPORT_ROOTS,
        extra_sys_paths=(ROOT,),
    ):
        from sanity_services.fastapi import create_app

        return create_app()


def build_mounts() -> dict[str, ServiceMount]:
    return {
        "auth": ServiceMount(
            name="auth",
            mount_path="/auth",
            app_factory=load_auth_app,
            health_path="/health",
        ),
        "catalog": ServiceMount(
            name="catalog",
            mount_path="/catalog",
            app_factory=load_catalog_app,
            health_path="/health",
        ),
        "cart": ServiceMount(
            name="cart",
            mount_path="/cart",
            app_factory=load_shopping_cart_app,
            health_path="/api/v1/health",
        ),
        "orders": ServiceMount(
            name="orders",
            mount_path="/orders",
            app_factory=load_order_app,
            health_path="/api/v1/health",
        ),
        "notifications": ServiceMount(
            name="notifications",
            mount_path="/notifications",
            app_factory=load_notification_app,
            health_path="/api/v1/health",
        ),
        "payments": ServiceMount(
            name="payments",
            mount_path="/payments",
            app_factory=load_payment_app,
            health_path="/health",
        ),
    }
