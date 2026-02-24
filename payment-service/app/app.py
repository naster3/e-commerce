"""Main Flask application for the payment service."""

import logging
import sys
from pathlib import Path

from flask import Flask
from flask_cors import CORS
from prometheus_flask_exporter import PrometheusMetrics

from .config import settings
from .api.routes import health_bp, payment_bp, webhook_bp
from .utils import close_db, init_db, setup_logging
from .utils.runtime import bootstrap_background_workers, shutdown_background_workers

ROOT_DIR = Path(__file__).resolve().parents[2]
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from shared.http import register_standard_error_handlers, register_trace_middleware
from shared.runtime import RuntimeLifecycle, should_auto_create_schema


setup_logging()
logger = logging.getLogger(__name__)
_runtime_lifecycle = RuntimeLifecycle(
    extension_key="runtime_state",
    bootstrap=lambda: bootstrap_background_workers(logger=logger),
    shutdown=lambda state: shutdown_background_workers(state, logger=logger),
    logger=logger,
)


def create_app():
    """Application factory."""
    app = Flask(__name__)

    app.config["SECRET_KEY"] = settings.SECRET_KEY
    app.config["DEBUG"] = settings.DEBUG
    app.config["JSON_SORT_KEYS"] = False
    # Keep /metrics custom endpoint for business counters, expose HTTP metrics on /internal/metrics.
    PrometheusMetrics(app, path="/internal/metrics").info(
        "app_info",
        "Payment Service",
        version=settings.APP_VERSION,
    )

    register_trace_middleware(app, "payment-service")

    CORS(
        app,
        resources={
            r"/api/*": {
                "origins": settings.CORS_ORIGINS,
                "methods": ["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
                "allow_headers": [
                    "Content-Type",
                    "Authorization",
                    "X-Trace-ID",
                    "X-API-Key",
                ],
            }
        },
    )

    with app.app_context():
        init_db()
        if should_auto_create_schema(
            settings.ENVIRONMENT,
            service_flag="PAYMENT_AUTO_CREATE_SCHEMA",
        ):
            from .utils import create_tables

            try:
                create_tables()
                logger.info("Database tables created")
            except Exception as exc:
                logger.warning("Could not create tables: %s", exc)
        else:
            logger.info(
                "Skipping ORM auto-create for payment-service (env=%s). Use migrations.",
                settings.ENVIRONMENT,
            )

    app.register_blueprint(health_bp)
    app.register_blueprint(payment_bp)
    app.register_blueprint(webhook_bp)

    app.teardown_appcontext(close_db)
    register_error_handlers(app)

    _runtime_lifecycle.start(app)

    logger.info(
        "Payment Service started - Version: %s, Environment: %s",
        settings.APP_VERSION,
        settings.ENVIRONMENT,
    )
    return app


def register_error_handlers(app: Flask):
    """Register global error handlers."""
    register_standard_error_handlers(
        app,
        code_mappings={
            404: ("NOT_FOUND", "Endpoint no encontrado"),
            405: ("METHOD_NOT_ALLOWED", "Metodo HTTP no permitido"),
            500: ("INTERNAL_ERROR", "Error interno del servidor"),
        },
        unhandled_error_code="INTERNAL_ERROR",
        unhandled_error_message="Error inesperado en el servidor",
        logger=logger,
    )


app = create_app()


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=settings.PORT, debug=settings.DEBUG)
