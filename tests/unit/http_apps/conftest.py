from __future__ import annotations

import importlib.util
import os
import sys
from contextlib import asynccontextmanager
from pathlib import Path

import pytest


ROOT = Path(__file__).resolve().parents[3]
SERVICE_ROOTS = (
    ROOT / "order-service",
    ROOT / "carrito",
    ROOT / "notification-service",
)
LEGACY_NAMES = [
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


def module_origin(module_name: str) -> Path | None:
    module = sys.modules.get(module_name)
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


def is_service_alias(path: Path | None) -> bool:
    if path is None:
        return False
    for service_root in SERVICE_ROOTS:
        try:
            path.relative_to(service_root.resolve())
            return True
        except ValueError:
            continue
    return False


def purge_legacy_modules() -> None:
    for name in list(sys.modules.keys()):
        if any(name == item or name.startswith(f"{item}.") for item in LEGACY_NAMES):
            sys.modules.pop(name, None)


def load_module(module_name: str, file_path: Path):
    purge_legacy_modules()
    spec = importlib.util.spec_from_file_location(module_name, str(file_path))
    if spec is None or spec.loader is None:
        raise RuntimeError(f"Cannot load module from {file_path}")
    module = importlib.util.module_from_spec(spec)
    sys.modules[module_name] = module
    spec.loader.exec_module(module)
    return module


def load_module_without_purge(module_name: str, file_path: Path):
    spec = importlib.util.spec_from_file_location(module_name, str(file_path))
    if spec is None or spec.loader is None:
        raise RuntimeError(f"Cannot load module from {file_path}")
    module = importlib.util.module_from_spec(spec)
    sys.modules[module_name] = module
    spec.loader.exec_module(module)
    return module


@asynccontextmanager
async def noop_lifespan(_app):
    yield


@pytest.fixture(scope="module")
def standalone_order_and_notification_modules():
    os.environ["JWT_SECRET"] = "test-secret"
    os.environ["JWT_SECRET_KEY"] = "test-secret"
    os.environ["NOTIFICATION_AUTO_CREATE_SCHEMA"] = "false"
    purge_legacy_modules()

    notification_module = load_module_without_purge(
        "test_notification_fastapi_app_isolated",
        ROOT / "notification-service" / "http_api" / "app.py",
    )
    notification_module.app.router.lifespan_context = noop_lifespan

    order_module = load_module_without_purge(
        "test_order_fastapi_app_isolated",
        ROOT / "order-service" / "fastapi" / "app.py",
    )
    return order_module, notification_module


@pytest.fixture(scope="module")
def order_fastapi_module(standalone_order_and_notification_modules):
    order_module, _notification_module = standalone_order_and_notification_modules
    return order_module


@pytest.fixture(scope="module")
def notification_fastapi_module(standalone_order_and_notification_modules):
    _order_module, notification_module = standalone_order_and_notification_modules
    return notification_module


@pytest.fixture(scope="module")
def cart_fastapi_module():
    os.environ["JWT_SECRET"] = "test-secret"
    os.environ["JWT_SECRET_KEY"] = "test-secret"
    os.environ["SHOPPING_AUTO_CREATE_SCHEMA"] = "false"
    return load_module("test_cart_fastapi_app", ROOT / "carrito" / "fastapi" / "app.py")
