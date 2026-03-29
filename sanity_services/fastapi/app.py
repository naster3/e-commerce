"""FastAPI version of the Sanity catalog service."""

from __future__ import annotations

import logging
import sys
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

FASTAPI_ROOT = Path(__file__).resolve().parent
SERVICE_ROOT = FASTAPI_ROOT.parent
ROOT_DIR = SERVICE_ROOT.parent
LEGACY_NAMES_TO_PURGE = [
    "config",
    "api",
    "routes",
    "models",
    "extensions",
    "utils",
    "domain",
    "application",
    "infrastructure",
    "schemas",
    "services",
    "validators",
    "core",
]


def _purge_legacy_aliases() -> None:
    for alias in list(sys.modules.keys()):
        if not any(alias == name or alias.startswith(f"{name}.") for name in LEGACY_NAMES_TO_PURGE):
            continue
        module = sys.modules.get(alias)
        module_file = getattr(module, "__file__", "")
        if module_file and str(ROOT_DIR) in str(module_file):
            del sys.modules[alias]


def _prioritize_path(path: Path) -> None:
    path_str = str(path)
    if path_str in sys.path:
        sys.path.remove(path_str)
    sys.path.insert(0, path_str)


_purge_legacy_aliases()
_prioritize_path(ROOT_DIR)
_prioritize_path(SERVICE_ROOT)
_prioritize_path(FASTAPI_ROOT)

from sanity_services.config.settings import Config
from sanity_services.infrastructure.sanity.client import sanity_service
from shared.http.asgi import register_trace_middleware
from sanity_services.fastapi.catalog_fastapi_dependencies import product_service, validator
from sanity_services.fastapi.catalog_fastapi_routes import create_catalog_router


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
            debug_enabled=Config.DEBUG,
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


app = create_app()
