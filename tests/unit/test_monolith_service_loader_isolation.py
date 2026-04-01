from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

from shared.runtime import isolated_service_imports


GENERIC_ALIASES = (
    "config",
    "application",
    "domain",
    "infrastructure",
    "schemas",
    "services",
)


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


def _is_within(path: Path | None, root: Path) -> bool:
    if path is None:
        return False
    try:
        path.relative_to(root.resolve())
        return True
    except ValueError:
        return False


def _load_module(module_name: str, file_path: Path):
    spec = importlib.util.spec_from_file_location(module_name, str(file_path))
    if spec is None or spec.loader is None:
        raise RuntimeError(f"Cannot load module from {file_path}")

    module = importlib.util.module_from_spec(spec)
    sys.modules[module_name] = module
    spec.loader.exec_module(module)
    return module


def _write_fake_service(service_root: Path, *, service_name: str) -> Path:
    service_root.mkdir(parents=True, exist_ok=True)
    (service_root / "config.py").write_text(f"SERVICE_NAME = {service_name!r}\n", encoding="utf-8")
    (service_root / "application.py").write_text("MARKER = 'application'\n", encoding="utf-8")
    (service_root / "entrypoint.py").write_text(
        "import config\n"
        "import application\n"
        "IMPORTED_SERVICE_NAME = config.SERVICE_NAME\n"
        "APPLICATION_MARKER = application.MARKER\n",
        encoding="utf-8",
    )
    return service_root / "entrypoint.py"


def test_monolith_service_loader_does_not_leak_generic_aliases(tmp_path):
    order_root = tmp_path / "order-service"
    cart_root = tmp_path / "shooping"
    notification_root = tmp_path / "notification-service"
    service_roots = (order_root, cart_root, notification_root)

    order_entrypoint = _write_fake_service(order_root, service_name="orders")
    cart_entrypoint = _write_fake_service(cart_root, service_name="cart")
    notification_entrypoint = _write_fake_service(notification_root, service_name="notifications")

    with isolated_service_imports(
        service_roots=service_roots,
        extra_sys_paths=(order_root, cart_root, notification_root),
    ):
        for module_name, file_path in (
            ("test_isolated_orders", order_entrypoint),
            ("test_isolated_cart", cart_entrypoint),
            ("test_isolated_notifications", notification_entrypoint),
        ):
            module = _load_module(module_name, file_path)
            assert module.IMPORTED_SERVICE_NAME in {"orders", "cart", "notifications"}
            assert module.APPLICATION_MARKER == "application"

    leaked = {
        module_name: str(origin)
        for module_name in GENERIC_ALIASES
        if any(_is_within(origin := _module_origin(module_name), root) for root in service_roots)
    }
    assert leaked == {}


def test_monolith_service_loader_ignores_preloaded_conflicting_aliases(tmp_path):
    order_root = tmp_path / "order-service"
    notification_root = tmp_path / "notification-service"
    service_roots = (order_root, notification_root)

    order_entrypoint = _write_fake_service(order_root, service_name="orders")
    _write_fake_service(notification_root, service_name="notifications")

    original_sys_path = list(sys.path)
    try:
        sys.path.insert(0, str(notification_root))
        preloaded_config = _load_module("test_notification_config", notification_root / "config.py")
        sys.modules["config"] = preloaded_config
        assert _is_within(_module_origin("config"), notification_root)
    finally:
        sys.path[:] = original_sys_path

    with isolated_service_imports(service_roots=service_roots, extra_sys_paths=(order_root,)):
        module = _load_module("test_isolated_orders_conflict", order_entrypoint)
        assert module.IMPORTED_SERVICE_NAME == "orders"

    assert sys.modules.get("config") is preloaded_config
