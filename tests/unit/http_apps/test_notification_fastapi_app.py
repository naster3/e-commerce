from __future__ import annotations

from pathlib import Path
import sys

from fastapi.testclient import TestClient
from shared.runtime import load_module_from_file

ROOT = Path(__file__).resolve().parents[3]
SERVICE_ROOTS = (
    ROOT / "order-service",
    ROOT / "carrito",
    ROOT / "notification-service",
)


def _load_module(module_name: str, file_path: Path):
    sys.modules.pop(module_name, None)
    return load_module_from_file(module_name, file_path, reuse_existing=False)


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


def test_notification_fastapi_root_and_unauthorized_shape(notification_fastapi_module):
    client = TestClient(notification_fastapi_module.app)

    root_response = client.get("/")
    assert root_response.status_code == 200
    assert root_response.json()["service"] == "Notification Service"

    unauthorized_response = client.get("/api/v1/notifications")
    assert unauthorized_response.status_code == 401
    payload = unauthorized_response.json()
    assert payload["error"] == "UNAUTHORIZED"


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
