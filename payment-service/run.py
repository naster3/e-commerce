"""Script para ejecutar el servicio de pagos."""

from __future__ import annotations

from pathlib import Path
import sys

import uvicorn

SERVICE_ROOT = Path(__file__).resolve().parent
if str(SERVICE_ROOT) not in sys.path:
    sys.path.insert(0, str(SERVICE_ROOT))

from fastapi_app import settings


def run() -> None:
    uvicorn.run(
        "fastapi_app:create_app",
        host=getattr(settings, "HOST", "127.0.0.1"),
        port=settings.PORT,
        reload=settings.DEBUG,
        factory=True,
        app_dir=str(SERVICE_ROOT),
    )


if __name__ == "__main__":
    print(
        f"""
Payment Service
Version: {settings.APP_VERSION}
Environment: {settings.ENVIRONMENT}
Port: {settings.PORT}
Debug: {settings.DEBUG}

Gateways available:
- Stripe: {"yes" if settings.stripe else "no"}
- Azul: {"yes" if settings.azul else "no"}

Health: http://localhost:{settings.PORT}/health
Metrics: http://localhost:{settings.PORT}/metrics
"""
    )
    run()
