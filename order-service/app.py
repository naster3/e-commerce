"""Order service Flask app."""

import logging
import sys
from pathlib import Path

from flask import Flask, jsonify
from flask_cors import CORS
from prometheus_flask_exporter import PrometheusMetrics

from api import orders_bp, register_error_handlers
from config import get_config
from infrastructure.runtime import bootstrap_background_workers, shutdown_background_workers

ROOT_DIR = Path(__file__).resolve().parents[1]
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from shared.http import register_trace_middleware
from shared.runtime import RuntimeLifecycle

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
    PrometheusMetrics(app).info("app_info", "Order Service", version="1.0.0")

    config = get_config()
    app.config.from_object(config)

    register_trace_middleware(app, "order-service")
    CORS(app, origins=config.CORS_ORIGINS)

    app.register_blueprint(orders_bp)
    register_error_handlers(app)

    @app.route("/api/v1/health", methods=["GET"])
    def health_check():
        return jsonify({"status": "healthy", "service": "order-service", "version": "1.0.0"}), 200

    @app.route("/", methods=["GET"])
    def root():
        return jsonify(
            {
                "service": "Order Service API",
                "version": "1.0.0",
                "endpoints": {
                    "health": "/api/v1/health",
                    "orders": "/api/v1/orders",
                    "docs": "/docs",
                },
            }
        ), 200

    _runtime_lifecycle.start(app)

    return app


if __name__ == "__main__":
    app = create_app()
    config = get_config()
    app.run(host=config.HOST, port=config.PORT, debug=config.DEBUG)
