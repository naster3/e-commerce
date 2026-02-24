"""Contract tests for OpenAPI specs vs backend routes and frontend usage."""

from __future__ import annotations

import json
import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, Iterable, List, Set, Tuple


ROOT_DIR = Path(__file__).resolve().parents[2]
OPENAPI_DIR = ROOT_DIR / "docs" / "openapi"
CHANGELOG_PATH = ROOT_DIR / "docs" / "api" / "CHANGELOG.md"
HTTP_METHODS = {"GET", "POST", "PUT", "PATCH", "DELETE"}
SEMVER_RE = re.compile(r"^\d+\.\d+\.\d+$")


@dataclass(frozen=True)
class RouteSource:
    file: Path
    default_prefix: str
    router_prefixes: Dict[str, str] = field(default_factory=dict)


SERVICE_SPECS: Dict[str, Path] = {
    "auth": OPENAPI_DIR / "auth.openapi.json",
    "catalog": OPENAPI_DIR / "catalog.openapi.json",
    "cart": OPENAPI_DIR / "cart.openapi.json",
    "orders": OPENAPI_DIR / "orders.openapi.json",
    "payments": OPENAPI_DIR / "payments.openapi.json",
    "notifications": OPENAPI_DIR / "notifications.openapi.json",
}


ROUTE_SOURCES: Dict[str, List[RouteSource]] = {
    "auth": [
        RouteSource(ROOT_DIR / "login_jwt" / "app.py", "/auth"),
        RouteSource(ROOT_DIR / "login_jwt" / "routes" / "auth" / "register_login.py", "/auth/auth"),
        RouteSource(ROOT_DIR / "login_jwt" / "routes" / "auth" / "token.py", "/auth/auth"),
        RouteSource(ROOT_DIR / "login_jwt" / "routes" / "auth" / "profile.py", "/auth/auth"),
    ],
    "catalog": [
        RouteSource(ROOT_DIR / "sanity_services" / "app.py", "/catalog"),
        RouteSource(ROOT_DIR / "sanity_services" / "routes" / "product_routes.py", "/catalog/api/products"),
        RouteSource(ROOT_DIR / "sanity_services" / "routes" / "product_search_routes.py", "/catalog/api/products"),
        RouteSource(ROOT_DIR / "sanity_services" / "routes" / "product_special_routes.py", "/catalog/api/products"),
    ],
    "cart": [
        RouteSource(ROOT_DIR / "shooping" / "app.py", "/cart"),
        RouteSource(ROOT_DIR / "shooping" / "api" / "v1" / "health.py", "/cart/api/v1"),
        RouteSource(ROOT_DIR / "shooping" / "api" / "v1" / "carts_routes" / "commands.py", "/cart/api/v1"),
        RouteSource(ROOT_DIR / "shooping" / "api" / "v1" / "carts_routes" / "queries.py", "/cart/api/v1"),
    ],
    "orders": [
        RouteSource(ROOT_DIR / "order-service" / "app.py", "/orders"),
        RouteSource(
            ROOT_DIR / "order-service" / "api" / "orders_routes" / "commands.py",
            "/orders/api/v1/orders",
        ),
        RouteSource(
            ROOT_DIR / "order-service" / "api" / "orders_routes" / "queries.py",
            "/orders/api/v1/orders",
        ),
    ],
    "payments": [
        RouteSource(
            ROOT_DIR / "payment-service" / "app" / "routes" / "payments.py",
            "/payments/api/payments",
            {"payment_bp": "/payments/api/payments"},
        ),
        RouteSource(
            ROOT_DIR / "payment-service" / "app" / "routes" / "webhooks.py",
            "/payments",
            {
                "webhook_bp": "/payments/webhooks",
                "health_bp": "/payments",
            },
        ),
    ],
    "notifications": [
        RouteSource(ROOT_DIR / "notification-service" / "app.py", "/notifications"),
        RouteSource(ROOT_DIR / "notification-service" / "api" / "v1" / "routes_status.py", "/notifications/api/v1"),
        RouteSource(
            ROOT_DIR / "notification-service" / "api" / "v1" / "routes_notifications" / "notifications.py",
            "/notifications/api/v1",
        ),
        RouteSource(
            ROOT_DIR / "notification-service" / "api" / "v1" / "routes_notifications" / "test_notification.py",
            "/notifications/api/v1",
        ),
        RouteSource(
            ROOT_DIR / "notification-service" / "api" / "v1" / "routes_notifications" / "webhook.py",
            "/notifications/api/v1",
        ),
    ],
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
    ("POST", "/payments/api/payments/refund")
}


ROUTE_RE = re.compile(
    r"@(?P<router>\w+)\.route\(\s*['\"](?P<path>[^'\"]*)['\"]\s*(?:,\s*methods\s*=\s*\[(?P<methods>[^\]]*)\])?",
    re.MULTILINE,
)
METHOD_RE = re.compile(r"['\"]([A-Z]+)['\"]")
PARAM_RE = re.compile(r"<(?:[^:<>]+:)?([^<>]+)>")


def _normalize_path(path: str) -> str:
    path = PARAM_RE.sub(r"{\1}", path)
    if not path.startswith("/"):
        path = f"/{path}"
    path = re.sub(r"/+", "/", path)
    if path != "/" and path.endswith("/"):
        path = path[:-1]
    return path


def _join_prefix(prefix: str, route_path: str) -> str:
    clean_prefix = _normalize_path(prefix)
    if route_path in ("", "/"):
        return clean_prefix
    return _normalize_path(f"{clean_prefix}/{route_path.lstrip('/')}")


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


def _extract_route_ops(source: RouteSource) -> Set[Tuple[str, str]]:
    content = source.file.read_text(encoding="utf-8")
    ops: Set[Tuple[str, str]] = set()
    for match in ROUTE_RE.finditer(content):
        router = match.group("router")
        route_path = match.group("path") or ""
        methods_raw = match.group("methods") or ""
        methods = set(METHOD_RE.findall(methods_raw)) or {"GET"}
        prefix = source.router_prefixes.get(router, source.default_prefix)
        full_path = _join_prefix(prefix, route_path)
        for method in methods:
            if method in HTTP_METHODS:
                ops.add((method, full_path))
    return ops


def _service_route_ops(service: str) -> Set[Tuple[str, str]]:
    ops: Set[Tuple[str, str]] = set()
    for source in ROUTE_SOURCES[service]:
        if not source.file.exists():
            raise AssertionError(f"Missing route source: {source.file}")
        ops.update(_extract_route_ops(source))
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
        backend_ops = _service_route_ops(service)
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
