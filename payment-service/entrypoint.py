"""Entrypoint publico del servicio de pagos.

Este modulo es el punto de carga estable para el gateway, los tests y el
arranque standalone del servicio sin depender del alias historico
`fastapi_app.py`.
"""

from __future__ import annotations

import sys
import threading
from pathlib import Path
from typing import Any

from shared.http import LazyApplication
from shared.runtime import isolated_service_imports, should_auto_create_schema

ROOT = Path(__file__).resolve().parent.parent
SERVICE_ROOT = ROOT / "payment-service"


class PaymentRuntime:
    def __init__(self, *, settings: Any, create_fastapi_app: Any, payment_dependencies: Any) -> None:
        self.settings = settings
        self.create_fastapi_app = create_fastapi_app
        self.payment_dependencies = payment_dependencies


class RuntimeAttrProxy:
    def __init__(self, attr_name: str) -> None:
        self._attr_name = attr_name

    def __getattr__(self, item: str) -> Any:
        return getattr(getattr(get_runtime(), self._attr_name), item)


def _load_runtime() -> PaymentRuntime:
    with isolated_service_imports(
        service_roots=(SERVICE_ROOT,),
        extra_sys_paths=(ROOT, SERVICE_ROOT),
    ):
        for module_name in list(sys.modules.keys()):
            if module_name == "app" or module_name.startswith("app."):
                sys.modules.pop(module_name, None)

        from app.config import settings as loaded_settings
        from app.fastapi import create_app as create_fastapi_app
        from app.fastapi import dependencies as loaded_payment_dependencies

        return PaymentRuntime(
            settings=loaded_settings,
            create_fastapi_app=create_fastapi_app,
            payment_dependencies=loaded_payment_dependencies,
        )


_runtime_instance: PaymentRuntime | None = None
_runtime_lock = threading.Lock()


def get_runtime() -> PaymentRuntime:
    global _runtime_instance
    runtime = _runtime_instance
    if runtime is not None:
        return runtime

    with _runtime_lock:
        if _runtime_instance is None:
            _runtime_instance = _load_runtime()
        runtime = _runtime_instance
        assert runtime is not None
        return runtime


settings = RuntimeAttrProxy("settings")
payment_dependencies = RuntimeAttrProxy("payment_dependencies")


def _schema_guard_reference() -> bool:
    runtime = get_runtime()
    return should_auto_create_schema(
        runtime.settings.ENVIRONMENT,
        service_flag="PAYMENT_AUTO_CREATE_SCHEMA",
    )


def create_app():
    _schema_guard_reference()
    return get_runtime().create_fastapi_app()


app = LazyApplication(create_app)
