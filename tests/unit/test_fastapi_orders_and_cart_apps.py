from __future__ import annotations

import importlib.util
import os
import sys
from contextlib import asynccontextmanager
from pathlib import Path

import pytest
from fastapi.testclient import TestClient


ROOT = Path(__file__).resolve().parents[2]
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


def _module_origin(module_name: str) -> Path | None:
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


def _is_service_alias(path: Path | None) -> bool:
    if path is None:
        return False
    for service_root in SERVICE_ROOTS:
        try:
            path.relative_to(service_root.resolve())
            return True
        except ValueError:
            continue
    return False


def _purge_legacy_modules():
    for name in list(sys.modules.keys()):
        if any(name == item or name.startswith(f"{item}.") for item in LEGACY_NAMES):
            sys.modules.pop(name, None)


def _load_module(module_name: str, file_path: Path):
    _purge_legacy_modules()
    spec = importlib.util.spec_from_file_location(module_name, str(file_path))
    if spec is None or spec.loader is None:
        raise RuntimeError(f"Cannot load module from {file_path}")
    module = importlib.util.module_from_spec(spec)
    sys.modules[module_name] = module
    spec.loader.exec_module(module)
    return module


def _load_module_without_purge(module_name: str, file_path: Path):
    spec = importlib.util.spec_from_file_location(module_name, str(file_path))
    if spec is None or spec.loader is None:
        raise RuntimeError(f"Cannot load module from {file_path}")
    module = importlib.util.module_from_spec(spec)
    sys.modules[module_name] = module
    spec.loader.exec_module(module)
    return module


@asynccontextmanager
async def _noop_lifespan(_app):
    yield


@pytest.fixture(scope="module")
def standalone_order_and_notification_modules():
    os.environ["JWT_SECRET"] = "test-secret"
    os.environ["JWT_SECRET_KEY"] = "test-secret"
    os.environ["NOTIFICATION_AUTO_CREATE_SCHEMA"] = "false"
    _purge_legacy_modules()

    notification_module = _load_module_without_purge(
        "test_notification_fastapi_app_isolated",
        ROOT / "notification-service" / "http_api" / "app.py",
    )
    notification_module.app.router.lifespan_context = _noop_lifespan

    order_module = _load_module_without_purge(
        "test_order_fastapi_app_isolated",
        ROOT / "order-service" / "fastapi" / "app.py",
    )
    return order_module, notification_module


@pytest.fixture(scope="module")
def order_fastapi_module(standalone_order_and_notification_modules):
    order_module, _notification_module = standalone_order_and_notification_modules
    return order_module


@pytest.fixture(scope="module")
def cart_fastapi_module():
    os.environ["JWT_SECRET"] = "test-secret"
    os.environ["JWT_SECRET_KEY"] = "test-secret"
    os.environ["SHOPPING_AUTO_CREATE_SCHEMA"] = "false"
    return _load_module("test_cart_fastapi_app", ROOT / "carrito" / "fastapi" / "app.py")


@pytest.fixture(scope="module")
def notification_fastapi_module(standalone_order_and_notification_modules):
    _order_module, notification_module = standalone_order_and_notification_modules
    return notification_module


def test_order_fastapi_status_catalog_requires_valid_auth(monkeypatch, order_fastapi_module):
    monkeypatch.setattr(order_fastapi_module.order_auth, "verify_jwt", lambda token: {"user_id": "u1", "roles": ["admin"]})

    client = TestClient(order_fastapi_module.app)
    response = client.get("/api/v1/orders/statuses", headers={"Authorization": "Bearer token"})

    assert response.status_code == 200
    payload = response.json()
    assert "statuses" in payload
    assert any(item["value"] == "CREATED" for item in payload["statuses"])
    assert response.headers["X-Service-Name"] == "order-service"


def test_order_and_notification_modules_do_not_bootstrap_runtime_on_import(monkeypatch):
    monkeypatch.setenv("JWT_SECRET", "test-secret")
    monkeypatch.setenv("JWT_SECRET_KEY", "test-secret")
    monkeypatch.setenv("NOTIFICATION_AUTO_CREATE_SCHEMA", "false")

    order_module = _load_module("test_order_fastapi_app_lazy_import", ROOT / "order-service" / "fastapi" / "app.py")
    notification_module = _load_module(
        "test_notification_fastapi_app_lazy_import",
        ROOT / "notification-service" / "http_api" / "app.py",
    )

    assert order_module._runtime_instance is None
    assert order_module._app_instance is None
    assert notification_module._runtime_instance is None
    assert notification_module._app_instance is None


def test_order_fastapi_missing_idempotency_key_returns_400(monkeypatch, order_fastapi_module):
    monkeypatch.setattr(order_fastapi_module.order_auth, "verify_jwt", lambda token: {"user_id": "u1", "roles": ["admin"]})

    client = TestClient(order_fastapi_module.app)
    response = client.post(
        "/api/v1/orders",
        headers={"Authorization": "Bearer token"},
        json={"customer": {}, "items": []},
    )

    assert response.status_code == 400
    payload = response.json()
    assert payload["error"] == "MissingIdempotencyKey"


def test_order_fastapi_bootstraps_and_shuts_down_background_runtime(order_fastapi_module):
    runtime = order_fastapi_module.get_runtime()
    calls: list[tuple[str, object]] = []

    object.__setattr__(
        runtime,
        "bootstrap_background_workers",
        lambda logger=None: calls.append(("bootstrap", logger)) or {"started": True},
    )
    object.__setattr__(
        runtime,
        "shutdown_background_workers",
        lambda state, logger=None: calls.append(("shutdown", state)),
    )

    with TestClient(order_fastapi_module.create_app()) as client:
        response = client.get("/api/v1/health")
        assert response.status_code == 200

    assert calls[0][0] == "bootstrap"
    assert calls[1] == ("shutdown", {"started": True})


def test_cart_fastapi_health_and_auth_shape(cart_fastapi_module):
    client = TestClient(cart_fastapi_module.app)

    health_response = client.get("/api/v1/health")
    assert health_response.status_code == 200
    assert health_response.json()["status"] == "healthy"

    unauthorized_response = client.post("/api/v1/carts", json={})
    assert unauthorized_response.status_code == 401
    payload = unauthorized_response.json()
    assert payload["error"] == "UNAUTHORIZED"
    assert payload["message"] == "Autenticacion requerida"


def test_cart_fastapi_module_does_not_build_app_on_import(monkeypatch):
    monkeypatch.setenv("JWT_SECRET", "test-secret")
    monkeypatch.setenv("JWT_SECRET_KEY", "test-secret")
    monkeypatch.setenv("SHOPPING_AUTO_CREATE_SCHEMA", "false")

    module = _load_module("test_cart_fastapi_app_lazy_import", ROOT / "carrito" / "fastapi" / "app.py")

    assert module.app._app is None


def test_cart_fastapi_uses_configured_cors_origins(monkeypatch):
    monkeypatch.setenv("JWT_SECRET", "test-secret")
    monkeypatch.setenv("JWT_SECRET_KEY", "test-secret")
    monkeypatch.setenv("SHOPPING_AUTO_CREATE_SCHEMA", "false")
    monkeypatch.setenv("CORS_ORIGINS", "https://shop.example.com, https://admin.example.com")

    module = _load_module("test_cart_fastapi_app_configured_cors", ROOT / "carrito" / "fastapi" / "app.py")
    app = module.create_app()
    cors_middleware = next(middleware for middleware in app.user_middleware if middleware.cls.__name__ == "CORSMiddleware")

    assert cors_middleware.kwargs["allow_origins"] == [
        "https://shop.example.com",
        "https://admin.example.com",
    ]


def test_notification_fastapi_root_and_unauthorized_shape(notification_fastapi_module):
    client = TestClient(notification_fastapi_module.app)

    root_response = client.get("/")
    assert root_response.status_code == 200
    assert root_response.json()["service"] == "Notification Service"

    unauthorized_response = client.get("/api/v1/notifications")
    assert unauthorized_response.status_code == 401
    payload = unauthorized_response.json()
    assert payload["error"] == "UNAUTHORIZED"


def test_standalone_fastapi_apps_do_not_collide_via_generic_aliases(standalone_order_and_notification_modules):
    order_module, notification_module = standalone_order_and_notification_modules
    assert notification_module.app is not None
    assert order_module.app is not None

    leaked = {
        module_name: str(origin)
        for module_name in (
            "config",
            "application",
            "domain",
            "infrastructure",
            "schemas",
            "services",
            "order_service_container",
            "order_fastapi_routes",
            "notification_service_container",
        )
        if _is_service_alias(origin := _module_origin(module_name))
    }
    assert leaked == {}
