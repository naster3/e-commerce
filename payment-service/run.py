"""Script para ejecutar el servicio de pagos."""

from __future__ import annotations

from pathlib import Path

from shared.runtime import (
    load_module_from_file,
    print_startup_banner,
    run_uvicorn_factory_app,
)

SERVICE_ROOT = Path(__file__).resolve().parent
ENTRYPOINT_MODULE = load_module_from_file(
    "payment_service_runtime_entrypoint",
    SERVICE_ROOT / "entrypoint.py",
)
settings = ENTRYPOINT_MODULE.settings


def run() -> None:
    run_uvicorn_factory_app(
        "entrypoint:create_app",
        host=getattr(settings, "HOST", "127.0.0.1"),
        port=settings.PORT,
        reload=settings.DEBUG,
        app_dir=str(SERVICE_ROOT),
    )


if __name__ == "__main__":
    print_startup_banner(
        "Payment Service",
        [
            ("Version", settings.APP_VERSION),
            ("Environment", settings.ENVIRONMENT),
            ("Port", settings.PORT),
            ("Debug", settings.DEBUG),
            "",
            "Gateways available:",
            f"- Stripe: {'yes' if settings.stripe else 'no'}",
            f"- Azul: {'yes' if settings.azul else 'no'}",
            "",
            f"Health: http://localhost:{settings.PORT}/health",
            f"Metrics: http://localhost:{settings.PORT}/metrics",
        ],
    )
    run()
