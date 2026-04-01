"""Script para ejecutar el servicio de pagos."""

from __future__ import annotations

import uvicorn

from fastapi_app import app, settings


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
    uvicorn.run(app, host=settings.HOST, port=settings.PORT, reload=settings.DEBUG)
