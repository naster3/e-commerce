"""Routers for native FastAPI payment service."""

from fastapi import APIRouter

from .health import router as health_router
from .payments import router as payments_router
from .webhooks import router as webhooks_router


def build_router() -> APIRouter:
    router = APIRouter()
    router.include_router(payments_router)
    router.include_router(webhooks_router)
    router.include_router(health_router)
    return router
