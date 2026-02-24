# MIT License - Shopping Cart Service
"""Main Flask app for shopping cart service."""

import logging
import os
import sys
from datetime import datetime, UTC
from pathlib import Path

from flask import Flask, jsonify
from flask_cors import CORS
from prometheus_flask_exporter import PrometheusMetrics

from api.v1 import carts_bp, health_bp
from infrastructure import db_config
from infrastructure.runtime import bootstrap_background_workers, shutdown_background_workers

ROOT_DIR = Path(__file__).resolve().parents[1]
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from shared.http import register_standard_error_handlers, register_trace_middleware
from shared.runtime import RuntimeLifecycle, should_auto_create_schema


logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger(__name__)
_runtime_lifecycle = RuntimeLifecycle(
    extension_key="runtime_state",
    bootstrap=lambda: bootstrap_background_workers(logger=logger),
    shutdown=lambda state: shutdown_background_workers(state, logger=logger),
    logger=logger,
)


def create_app():
    """Create Flask application."""
    app = Flask(__name__)
    app.config["JSON_SORT_KEYS"] = False
    app.config["JSONIFY_PRETTYPRINT_REGULAR"] = True
    PrometheusMetrics(app).info("app_info", "Cart Service", version="1.0.0")

    register_trace_middleware(app, "cart-service")

    CORS(
        app,
        resources={
            r"/api/*": {
                "origins": [
                    "http://localhost:3000",
                    "http://localhost:5173",
                    "http://127.0.0.1:3000",
                ],
                "methods": ["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
                "allow_headers": [
                    "Content-Type",
                    "Authorization",
                    "X-Correlation-ID",
                    "X-Requested-With",
                    "Accept",
                    "X-Trace-ID",
                ],
                "expose_headers": ["X-Correlation-ID", "X-Trace-ID"],
                "supports_credentials": False,
                "max_age": 3600,
            }
        },
    )

    if should_auto_create_schema(
        os.getenv("FLASK_ENV", "production"),
        service_flag="SHOPPING_AUTO_CREATE_SCHEMA",
    ):
        try:
            db_config.create_tables()
            logger.info("Database tables created/verified")
        except Exception as exc:
            logger.error("Error creating tables: %s", exc)
    else:
        logger.info("Skipping ORM auto-create for shopping-service. Use migrations.")

    app.register_blueprint(health_bp, url_prefix="/api/v1")
    app.register_blueprint(carts_bp, url_prefix="/api/v1")

    @app.route("/api/v1/docs")
    def docs():
        return jsonify(
            {
                "service": "Shopping Cart Service",
                "version": "1.0.0",
                "auth": {
                    "required": True,
                    "headers": ["Authorization: Bearer <jwt>"],
                },
                "endpoints": [
                    "POST /api/v1/carts",
                    "GET /api/v1/carts/<cart_id>",
                    "POST /api/v1/carts/<cart_id>/items",
                    "PATCH /api/v1/carts/<cart_id>/items/<item_id>",
                    "DELETE /api/v1/carts/<cart_id>/items/<item_id>",
                    "POST /api/v1/carts/<cart_id>/merge",
                    "GET /api/v1/carts/<cart_id>/prices",
                    "POST /api/v1/carts/<cart_id>/checkout",
                    "GET /api/v1/health",
                ],
            }
        )

    register_standard_error_handlers(
        app,
        code_mappings={
            404: ("NOT_FOUND", "Recurso no encontrado"),
            405: ("METHOD_NOT_ALLOWED", "Metodo HTTP no permitido"),
            500: ("INTERNAL_ERROR", "Error interno del servidor"),
        },
        unhandled_error_code="INTERNAL_ERROR",
        unhandled_error_message="Error interno del servidor",
        logger=logger,
    )

    @app.route("/")
    def index():
        return jsonify(
            {
                "service": "Shopping Cart Service",
                "version": "1.0.0",
                "api_version": "v1",
                "endpoints": {
                    "health": "/api/v1/health",
                    "docs": "/api/v1/docs",
                    "carts": "/api/v1/carts",
                },
                "timestamp": datetime.now(UTC).isoformat(),
            }
        )

    _runtime_lifecycle.start(app)

    logger.info("Flask app initialized")
    return app


app = create_app()


if __name__ == "__main__":
    port = int(os.getenv("PORT", "5000"))
    debug = os.getenv("FLASK_ENV", "production") == "development"
    logger.info("Starting server on port %s", port)
    app.run(host="0.0.0.0", port=port, debug=debug)
