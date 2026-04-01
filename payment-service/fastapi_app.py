"""Native FastAPI payment service entrypoint."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent.parent
SERVICE_ROOT = ROOT / "payment-service"

from shared.runtime import isolated_service_imports, should_auto_create_schema


@dataclass(frozen=True)
class PaymentRuntime:
    settings: object
    create_fastapi_app: object
    payment_dependencies: object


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


runtime = _load_runtime()
settings = runtime.settings
payment_dependencies = runtime.payment_dependencies


def _schema_guard_reference() -> bool:
    return should_auto_create_schema(
        settings.ENVIRONMENT,
        service_flag="PAYMENT_AUTO_CREATE_SCHEMA",
    )


def create_app():
    _schema_guard_reference()
    return runtime.create_fastapi_app()


app = create_app()
