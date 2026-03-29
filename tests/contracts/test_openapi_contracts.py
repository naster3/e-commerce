"""Contract tests for OpenAPI specs vs live FastAPI backend routes and frontend usage."""

from __future__ import annotations

import importlib.util
import json
import os
import re
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Callable, Dict, Set, Tuple

from fastapi import FastAPI
from fastapi.routing import APIRoute


ROOT_DIR = Path(__file__).resolve().parents[2]
OPENAPI_DIR = ROOT_DIR / "docs" / "openapi"
CHANGELOG_PATH = ROOT_DIR / "docs" / "api" / "CHANGELOG.md"
HTTP_METHODS = {"GET", "POST", "PUT", "PATCH", "DELETE"}
SEMVER_RE = re.compile(r"^\d+\.\d+\.\d+$")
LEGACY_MODULES = [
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
    "app",
]


@dataclass(frozen=True)
class ServiceAppSource:
    entrypoint: Path
    mount_prefix: str
    module_name: str
    build_app: Callable[[Any], FastAPI]


SERVICE_SPECS: Dict[str, Path] = {
    "auth": OPENAPI_DIR / "auth.openapi.json",
    "catalog": OPENAPI_DIR / "catalog.openapi.json",
    "cart": OPENAPI_DIR / "cart.openapi.json",
    "orders": OPENAPI_DIR / "orders.openapi.json",
    "payments": OPENAPI_DIR / "payments.openapi.json",
    "notifications": OPENAPI_DIR / "notifications.openapi.json",
}


SERVICE_APPS: Dict[str, ServiceAppSource] = {
    "auth": ServiceAppSource(
        entrypoint=ROOT_DIR / "login_jwt" / "fastapi_app.py",
        mount_prefix="/auth",
        module_name="contract_auth_fastapi_app_module",
        build_app=lambda module: module.create_app("testing"),
    ),
    "catalog": ServiceAppSource(
        entrypoint=ROOT_DIR / "sanity_services" / "fastapi" / "app.py",
        mount_prefix="/catalog",
        module_name="contract_catalog_fastapi_app_module",
        build_app=lambda module: module.create_app(),
    ),
    "cart": ServiceAppSource(
        entrypoint=ROOT_DIR / "shooping" / "fastapi" / "app.py",
        mount_prefix="/cart",
        module_name="contract_cart_fastapi_app_module",
        build_app=lambda module: module.create_app(),
    ),
    "orders": ServiceAppSource(
        entrypoint=ROOT_DIR / "order-service" / "fastapi" / "app.py",
        mount_prefix="/orders",
        module_name="contract_orders_fastapi_app_module",
        build_app=lambda module: module.create_app(),
    ),
    "payments": ServiceAppSource(
        entrypoint=ROOT_DIR / "payment-service" / "fastapi_app.py",
        mount_prefix="/payments",
        module_name="contract_payments_fastapi_app_module",
        build_app=lambda module: module.create_app(),
    ),
    "notifications": ServiceAppSource(
        entrypoint=ROOT_DIR / "notification-service" / "fastapi" / "app.py",
        mount_prefix="/notifications",
        module_name="contract_notifications_fastapi_app_module",
        build_app=lambda module: module.create_app(),
    ),
}


FRONTEND_CONTRACT: Set[Tuple[str, str]] = {
    ("POST", "/auth/auth/register"),
    ("POST", "/auth/auth/login"),
    ("GET", "/catalog/api/products"),
    ("GET", "/catalog/api/products/{product_id}"),
    ("GET", "/catalog/api/products/search"),
    ("GET", "/catalog/api/products/categories"),
    ("GET", "/catalog/api/products/featured"),
    ("GET", "/catalog/api/products/on-sale"),
    ("GET", "/catalog/api/products/{product_id}/related"),
    ("GET", "/catalog/api/products/stats"),
    ("POST", "/catalog/api/products/query"),
    ("POST", "/cart/api/v1/carts"),
    ("GET", "/cart/api/v1/carts/{cart_id}"),
    ("POST", "/cart/api/v1/carts/{cart_id}/items"),
    ("PATCH", "/cart/api/v1/carts/{cart_id}/items/{item_id}"),
    ("DELETE", "/cart/api/v1/carts/{cart_id}/items/{item_id}"),
    ("GET", "/cart/api/v1/carts/{cart_id}/prices"),
    ("POST", "/cart/api/v1/carts/{cart_id}/checkout"),
    ("POST", "/cart/api/v1/carts/{cart_id}/merge"),
    ("GET", "/orders/api/v1/orders"),
    ("POST", "/orders/api/v1/orders"),
    ("GET", "/orders/api/v1/orders/statuses"),
    ("GET", "/orders/api/v1/orders/{order_id}"),
    ("POST", "/orders/api/v1/orders/{order_id}/pay"),
    ("POST", "/orders/api/v1/orders/{order_id}/ship"),
    ("POST", "/orders/api/v1/orders/{order_id}/cancel"),
    ("GET", "/orders/api/v1/orders/{order_id}/timeline"),
    ("GET", "/orders/api/v1/health"),
    ("POST", "/payments/api/payments/create"),
    ("POST", "/payments/api/payments/refund"),
}


def _seed_runtime_env() -> None:
    defaults = {
        "SECRET_KEY": "test-secret-key-12345678901234567890",
        "JWT_SECRET_KEY": "test-jwt-secret-key-12345678901234567890",
        "JWT_SECRET": "test-jwt-secret-key-12345678901234567890",
        "JWT_ALGORITHM": "HS256",
        "AUTH_AUTO_CREATE_SCHEMA": "false",
        "SHOPPING_AUTO_CREATE_SCHEMA": "false",
        "PAYMENT_AUTO_CREATE_SCHEMA": "false",
        "NOTIFICATION_AUTO_CREATE_SCHEMA": "false",
        "MONOLITH_STRICT_STARTUP": "false",
    }
    for key, value in defaults.items():
        os.environ.setdefault(key, value)


def _normalize_path(path: str) -> str:
    path = re.sub(r"/+", "/", path)
    if not path.startswith("/"):
        path = f"/{path}"
    if path != "/" and path.endswith("/"):
        path = path[:-1]
    return path


def _join_mount(prefix: str, path: str) -> str:
    clean_prefix = _normalize_path(prefix)
    if path == "/":
        return clean_prefix
    return _normalize_path(f"{clean_prefix}/{path.lstrip('/')}")


def _purge_legacy_modules(service_root: Path) -> None:
    service_scope = str(service_root.parent)
    for name in list(sys.modules.keys()):
        if not any(name == alias or name.startswith(f"{alias}.") for alias in LEGACY_MODULES):
            continue
        module = sys.modules.get(name)
        module_file = getattr(module, "__file__", "") if module is not None else ""
        if module_file and service_scope not in str(module_file):
            sys.modules.pop(name, None)


def _load_service_app(source: ServiceAppSource):
    _seed_runtime_env()
    _purge_legacy_modules(source.entrypoint.parent)
    sys.modules.pop(source.module_name, None)

    spec = importlib.util.spec_from_file_location(source.module_name, str(source.entrypoint))
    if spec is None or spec.loader is None:
        raise AssertionError(f"Cannot load FastAPI entrypoint: {source.entrypoint}")

    module = importlib.util.module_from_spec(spec)
    sys.modules[source.module_name] = module
    spec.loader.exec_module(module)
    return source.build_app(module)


def _read_openapi_ops(path: Path) -> Set[Tuple[str, str]]:
    payload = json.loads(path.read_text(encoding="utf-8"))
    ops: Set[Tuple[str, str]] = set()
    for raw_path, methods in payload.get("paths", {}).items():
        normalized_path = _normalize_path(raw_path)
        if not isinstance(methods, dict):
            continue
        for method in methods.keys():
            method_upper = str(method).upper()
            if method_upper in HTTP_METHODS:
                ops.add((method_upper, normalized_path))
    return ops


def _extract_app_ops(service: str) -> Set[Tuple[str, str]]:
    source = SERVICE_APPS[service]
    app = _load_service_app(source)
    ops: Set[Tuple[str, str]] = set()
    for route in app.routes:
        if not isinstance(route, APIRoute):
            continue
        full_path = _join_mount(source.mount_prefix, route.path)
        for method in route.methods:
            if method in HTTP_METHODS:
                ops.add((method, full_path))
    return ops


def _all_spec_ops() -> Set[Tuple[str, str]]:
    ops: Set[Tuple[str, str]] = set()
    for spec_path in SERVICE_SPECS.values():
        ops.update(_read_openapi_ops(spec_path))
    return ops


def test_openapi_specs_exist_and_use_semver() -> None:
    for service, spec_path in SERVICE_SPECS.items():
        assert spec_path.exists(), f"Missing OpenAPI spec for {service}: {spec_path}"
        payload = json.loads(spec_path.read_text(encoding="utf-8"))
        assert payload.get("openapi", "").startswith("3."), f"{service} must use OpenAPI 3.x"
        info = payload.get("info", {})
        version = str(info.get("version", ""))
        assert SEMVER_RE.match(version), f"{service} must use SemVer in info.version"
        assert payload.get("paths"), f"{service} must declare at least one path"


def test_backend_routes_match_openapi_specs() -> None:
    for service, spec_path in SERVICE_SPECS.items():
        documented_ops = _read_openapi_ops(spec_path)
        backend_ops = _extract_app_ops(service)
        undocumented = sorted(backend_ops - documented_ops)
        stale = sorted(documented_ops - backend_ops)
        assert not undocumented, f"{service} has undocumented backend operations: {undocumented}"
        assert not stale, f"{service} spec has operations not found in backend routes: {stale}"


def test_frontend_contract_is_covered_by_openapi() -> None:
    all_ops = _all_spec_ops()
    missing = sorted(FRONTEND_CONTRACT - all_ops)
    assert not missing, f"Frontend calls without OpenAPI contract: {missing}"


def test_openapi_versions_are_in_changelog() -> None:
    assert CHANGELOG_PATH.exists(), f"Missing changelog: {CHANGELOG_PATH}"
    changelog = CHANGELOG_PATH.read_text(encoding="utf-8")
    for service, spec_path in SERVICE_SPECS.items():
        payload = json.loads(spec_path.read_text(encoding="utf-8"))
        version = payload.get("info", {}).get("version")
        marker = f"### {service} v{version}"
        assert marker in changelog, f"Missing changelog entry for {service} {version}"
