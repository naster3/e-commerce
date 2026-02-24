"""
Script para ejecutar el servicio de pagos.
"""
from app.app import app
from app.config import settings

if __name__ == "__main__":
    print(f"""
╔══════════════════════════════════════════════════════╗
║       Payment Service - Microservicio de Pagos      ║
║                  Versión {settings.APP_VERSION}                  ║
╚══════════════════════════════════════════════════════╝

Ambiente: {settings.ENVIRONMENT}
Puerto: {settings.PORT}
Debug: {settings.DEBUG}

Gateways disponibles:
- Stripe: {"✓" if settings.stripe else "✗"}
- Azul: {"✓" if settings.azul else "✗"}

API Base URL: http://localhost:{settings.PORT}
Health Check: http://localhost:{settings.PORT}/health
Métricas: http://localhost:{settings.PORT}/metrics

Presiona Ctrl+C para detener el servidor
""")
    
    app.run(
        host="0.0.0.0",
        port=settings.PORT,
        debug=settings.DEBUG
    )
