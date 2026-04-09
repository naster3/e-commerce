"""FastAPI version of the Sanity catalog service."""

from __future__ import annotations

import logging

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from sanity_services.config.settings import Config
from sanity_services.infrastructure.sanity.client import sanity_service
from shared.http import LazyApplication
from shared.http.asgi import register_trace_middleware
from sanity_services.fastapi.dependencies import product_service, validator
from sanity_services.fastapi.routes import create_catalog_router


logger = logging.getLogger(__name__)


def create_app() -> FastAPI:
    Config.validate()

    app = FastAPI(
        title="Sanity Products API",
        version="1.0.0",
        docs_url="/docs",
        redoc_url=None,
    )
    register_trace_middleware(app, "catalog-service")
    app.add_middleware(
        CORSMiddleware,
        allow_origins=Config.CORS_ORIGINS,
        allow_credentials=False,
        allow_methods=["GET", "POST", "OPTIONS"],
        allow_headers=["*"],
        expose_headers=["X-Trace-ID", "X-Service-Name"],
    )
    app.include_router(
        create_catalog_router(
            product_service=product_service,
            validator=validator,
            sanity_service=sanity_service,
            logger=logger,
            debug_query_enabled=Config.DEBUG and Config.DEBUG_QUERY_ENABLED,
        )
    )

    @app.get("/")
    async def index():
        return {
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

    @app.get("/health")
    async def health():
        return {"status": "healthy", "service": "sanity-products-api"}

    return app


app = LazyApplication(create_app)
