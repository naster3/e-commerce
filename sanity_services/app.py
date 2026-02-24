"""Main Flask app for Sanity products API."""

import sys
from pathlib import Path

from flask import Flask, jsonify
from flask_cors import CORS
from prometheus_flask_exporter import PrometheusMetrics

from api.routes.products import register_product_routes
from core.config import Config
from core.error_handlers import register_error_handlers

ROOT_DIR = Path(__file__).resolve().parents[1]
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from shared.http import register_trace_middleware


def create_app():
    """Create and configure Flask app."""
    app = Flask(__name__)
    app.config.from_object(Config)
    PrometheusMetrics(app).info("app_info", "Catalog Service", version="1.0.0")

    try:
        Config.validate()
    except ValueError as exc:
        print(f"Config error: {exc}")
        print("Set required environment variables in .env")
        raise SystemExit(1) from exc

    register_trace_middleware(app, "catalog-service")
    CORS(app, origins=Config.CORS_ORIGINS)

    register_error_handlers(app)
    register_product_routes(app)

    @app.route("/")
    def index():
        return jsonify(
            {
                "service": "Sanity Products API",
                "version": "1.0.0",
                "status": "running",
                "endpoints": {
                    "products": "/api/products",
                    "search": "/api/products/search",
                    "categories": "/api/products/categories",
                    "featured": "/api/products/featured",
                    "on_sale": "/api/products/on-sale",
                    "stats": "/api/products/stats",
                },
            }
        )

    @app.route("/health")
    def health():
        return jsonify({"status": "healthy", "service": "sanity-products-api"})

    return app


if __name__ == "__main__":
    app = create_app()
    print("=" * 50)
    print("Sanity Products API")
    print("=" * 50)
    print(f"Host: {Config.HOST}")
    print(f"Port: {Config.PORT}")
    print(f"Debug: {Config.DEBUG}")
    print(f"Sanity Project: {Config.SANITY_PROJECT_ID}")
    print(f"Dataset: {Config.SANITY_DATASET}")
    print("=" * 50)
    app.run(host=Config.HOST, port=Config.PORT, debug=Config.DEBUG)
