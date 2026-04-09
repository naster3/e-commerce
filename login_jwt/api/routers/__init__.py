"""Router assembly for the auth HTTP surface."""

from fastapi import APIRouter

from .profile import router as profile_router
from .register_login import router as register_login_router
from .token import router as token_router


def build_router(*, prefix: str = "/auth") -> APIRouter:
    router = APIRouter(prefix=prefix, tags=["auth"])
    router.include_router(register_login_router)
    router.include_router(token_router)
    router.include_router(profile_router)
    return router
