import logging
import sys
from pathlib import Path

from flask import Flask
from flask_cors import CORS
from prometheus_flask_exporter import PrometheusMetrics

from api.v1 import routes_notifications, routes_status
from config.settings import settings
from infrastructure.db.database import db
from infrastructure.mq.runtime import bootstrap_mq_runtime, shutdown_mq_runtime

ROOT_DIR = Path(__file__).resolve().parents[1]
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from shared.http import register_fallback_error_handler, register_trace_middleware
from shared.runtime import RuntimeLifecycle, should_auto_create_schema

logger = logging.getLogger(__name__)
_mq_lifecycle = RuntimeLifecycle(
    extension_key="mq_runtime",
    bootstrap=lambda: bootstrap_mq_runtime(
        notification_service=routes_notifications.notification_service,
        logger=logger,
        debug=settings.DEBUG,
    ),
    shutdown=lambda state: shutdown_mq_runtime(state, logger=logger),
    logger=logger,
)


def create_app():
    """Create and configure Flask application."""
    app = Flask(__name__)

    app.config["SECRET_KEY"] = settings.SECRET_KEY
    app.config["DEBUG"] = settings.DEBUG

    register_trace_middleware(app, "notification-service")
    register_fallback_error_handler(app, "notification-service")

    CORS(
        app,
        resources={
            r"/api/*": {
                "origins": settings.CORS_ORIGINS,
                "methods": ["GET", "POST", "PUT", "DELETE", "OPTIONS"],
                "allow_headers": ["Content-Type", "Authorization", "X-Trace-ID", "X-API-Key"],
            }
        },
    )

    logging.basicConfig(
        level=logging.INFO if not settings.DEBUG else logging.DEBUG,
        format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    )

    metrics = PrometheusMetrics(app)
    metrics.info("app_info", "Notification Service", version="1.0.0")

    if should_auto_create_schema(
        settings.FLASK_ENV,
        service_flag="NOTIFICATION_AUTO_CREATE_SCHEMA",
    ):
        try:
            db.create_tables()
            logging.info("Database tables created successfully")
        except Exception as exc:
            logging.error("Failed to create database tables: %s", exc)
    else:
        logging.info(
            "Skipping ORM auto-create for notification-service (env=%s). Use migrations.",
            settings.FLASK_ENV,
        )

    app.register_blueprint(routes_status.bp)
    app.register_blueprint(routes_notifications.bp)

    _mq_lifecycle.start(app)

    @app.route("/")
    def index():
        return {
            "service": "Notification Service",
            "version": "1.0.0",
            "status": "running",
        }

    return app


if __name__ == "__main__":
    app = create_app()
    app.run(host="0.0.0.0", port=8000, debug=settings.DEBUG)
