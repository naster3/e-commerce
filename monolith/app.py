"""
Monolithic backend entrypoint.

This app keeps Sanity Studio as external CMS editor and runs backend services
inside a single Flask+WSGI process.
"""
from __future__ import annotations

import importlib
import importlib.util
import os
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Callable, Dict

from flask import Flask, jsonify
from werkzeug.middleware.dispatcher import DispatcherMiddleware


ROOT = Path(__file__).resolve().parent.parent
LEGACY_NAMES_TO_PURGE = [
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
]


@dataclass
class ServiceMount:
    name: str
    mount_path: str
    root_dir: Path
    app_factory: Callable[[], Any]
    health_path: str


def _purge_modules_loaded_from(path: Path) -> None:
    path = path.resolve()
    for module_name in list(sys.modules.keys()):
        module = sys.modules.get(module_name)
        module_file = getattr(module, "__file__", None)
        if not module_file:
            continue
        try:
            module_path = Path(module_file).resolve()
        except (OSError, RuntimeError):
            continue
        if path in module_path.parents or module_path == path:
            del sys.modules[module_name]


def _purge_legacy_aliases() -> None:
    for alias in list(sys.modules.keys()):
        if not any(alias == name or alias.startswith(f"{name}.") for name in LEGACY_NAMES_TO_PURGE):
            continue

        module = sys.modules.get(alias)
        module_file = getattr(module, "__file__", "")
        if module_file and str(ROOT) in str(module_file):
            del sys.modules[alias]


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
    service_root = ROOT / "login_jwt"
    _purge_legacy_aliases()
    module = _load_module_from_file(
        "monolith_auth_app",
        service_root / "app.py",
        service_root,
    )
    env = os.getenv("MONOLITH_AUTH_ENV", "development")
    app = module.create_app(env)
    _purge_modules_loaded_from(service_root)
    return app


def _load_order_app() -> Any:
    service_root = ROOT / "order-service"
    _purge_legacy_aliases()
    module = _load_module_from_file(
        "monolith_order_app",
        service_root / "app.py",
        service_root,
    )
    app = module.create_app()
    _purge_modules_loaded_from(service_root)
    return app


def _load_notification_app() -> Any:
    service_root = ROOT / "notification-service"
    _purge_legacy_aliases()
    module = _load_module_from_file(
        "monolith_notification_app",
        service_root / "app.py",
        service_root,
    )
    app = module.create_app()
    _purge_modules_loaded_from(service_root)
    return app


def _load_sanity_products_app() -> Any:
    service_root = ROOT / "sanity_services"
    _purge_legacy_aliases()
    module = _load_module_from_file(
        "monolith_sanity_products_app",
        service_root / "app.py",
        service_root,
    )
    app = module.create_app()
    _purge_modules_loaded_from(service_root)
    return app


def _load_shopping_cart_app() -> Any:
    service_root = ROOT / "shooping"
    _purge_legacy_aliases()
    module = _load_module_from_file(
        "monolith_shopping_cart_app",
        service_root / "app.py",
        service_root,
    )
    app = module.create_app()
    _purge_modules_loaded_from(service_root)
    return app


def _load_payment_app() -> Any:
    service_root = ROOT / "payment-service"
    _purge_legacy_aliases()
    package_name = "monolith_payment_pkg"
    package_dir = service_root / "app"
    package_init = package_dir / "__init__.py"
    app_module_path = package_dir / "app.py"

    pkg_spec = importlib.util.spec_from_file_location(
        package_name,
        str(package_init),
        submodule_search_locations=[str(package_dir)],
    )
    if pkg_spec is None or pkg_spec.loader is None:
        raise RuntimeError(f"Cannot load package spec for {package_init}")

    pkg_module = importlib.util.module_from_spec(pkg_spec)
    sys.modules[package_name] = pkg_module
    pkg_spec.loader.exec_module(pkg_module)

    app_module_name = f"{package_name}.app"
    app_spec = importlib.util.spec_from_file_location(app_module_name, str(app_module_path))
    if app_spec is None or app_spec.loader is None:
        raise RuntimeError(f"Cannot load module spec for {app_module_path}")

    app_module = importlib.util.module_from_spec(app_spec)
    sys.modules[app_module_name] = app_module
    app_spec.loader.exec_module(app_module)

    app = app_module.create_app()
    _purge_modules_loaded_from(service_root)
    return app


def _build_mounts() -> Dict[str, ServiceMount]:
    return {
        "auth": ServiceMount(
            name="auth",
            mount_path="/auth",
            root_dir=ROOT / "login_jwt",
            app_factory=_load_auth_app,
            health_path="/health",
        ),
        "catalog": ServiceMount(
            name="catalog",
            mount_path="/catalog",
            root_dir=ROOT / "sanity_services",
            app_factory=_load_sanity_products_app,
            health_path="/health",
        ),
        "cart": ServiceMount(
            name="cart",
            mount_path="/cart",
            root_dir=ROOT / "shooping",
            app_factory=_load_shopping_cart_app,
            health_path="/api/v1/health",
        ),
        "orders": ServiceMount(
            name="orders",
            mount_path="/orders",
            root_dir=ROOT / "order-service",
            app_factory=_load_order_app,
            health_path="/api/v1/health",
        ),
        "notifications": ServiceMount(
            name="notifications",
            mount_path="/notifications",
            root_dir=ROOT / "notification-service",
            app_factory=_load_notification_app,
            health_path="/api/v1/health",
        ),
        "payments": ServiceMount(
            name="payments",
            mount_path="/payments",
            root_dir=ROOT / "payment-service",
            app_factory=_load_payment_app,
            health_path="/health",
        ),
    }


def _build_gateway_app(
    loaded_mounts: Dict[str, Any], mount_meta: Dict[str, ServiceMount]
) -> Flask:
    gateway = Flask(__name__)
    if str(ROOT) not in sys.path:
        sys.path.insert(0, str(ROOT))
    from shared.http import register_trace_middleware

    register_trace_middleware(gateway, "monolith-gateway")

    @gateway.route("/")
    def index() -> Any:
        return jsonify(
            {
                "service": "naster-monolith",
                "status": "running",
                "modules": {
                    name: {
                        "mounted": name in loaded_mounts,
                        "base_path": mount.mount_path,
                        "health_path": f"{mount.mount_path}{mount.health_path}",
                    }
                    for name, mount in mount_meta.items()
                },
            }
        )

    @gateway.route("/health")
    def health() -> Any:
        overall_ok = True
        services = {}

        for name, mount in mount_meta.items():
            service_app = loaded_mounts.get(name)
            if service_app is None:
                overall_ok = False
                services[name] = {"status": "down", "error": "failed to load"}
                continue

            try:
                with service_app.test_client() as client:
                    response = client.get(mount.health_path)
                ok = 200 <= response.status_code < 300
                overall_ok = overall_ok and ok
                services[name] = {
                    "status": "up" if ok else "degraded",
                    "status_code": response.status_code,
                }
            except Exception as exc:  # pragma: no cover - defensive
                overall_ok = False
                services[name] = {"status": "down", "error": str(exc)}

        return jsonify({"status": "healthy" if overall_ok else "degraded", "services": services}), (
            200 if overall_ok else 503
        )

    return gateway


def create_application() -> Any:
    if str(ROOT) not in sys.path:
        sys.path.insert(0, str(ROOT))
    from shared.security.secrets import validate_secret_provider_connectivity

    # In production strict mode, fail fast if secret manager is unreachable/misconfigured.
    validate_secret_provider_connectivity()

    mounts = _build_mounts()
    loaded_apps: Dict[str, Any] = {}
    mounted_wsgi_apps: Dict[str, Any] = {}
    load_errors: Dict[str, str] = {}

    for name, mount in mounts.items():
        try:
            app = mount.app_factory()
            loaded_apps[name] = app
            mounted_wsgi_apps[mount.mount_path] = app
        except SystemExit as exc:
            error_msg = f"SystemExit: {exc}"
            load_errors[name] = error_msg
            print(f"[monolith] failed to load {name} ({error_msg})", file=sys.stderr)
        except Exception as exc:
            error_msg = str(exc)
            load_errors[name] = error_msg
            print(f"[monolith] failed to load {name}: {error_msg}", file=sys.stderr)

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
            "Monolith startup failed. Missing required services -> "
            f"{missing_details}. "
            "Set MONOLITH_STRICT_STARTUP=false to allow degraded startup."
        )

    gateway = _build_gateway_app(loaded_apps, mounts)
    return DispatcherMiddleware(gateway.wsgi_app, mounted_wsgi_apps)


application = create_application()
