"""Router assembly for the auth HTTP surface.

The sub-routers stay split by responsibility:
- register/login
- token lifecycle
- profile/account actions

That keeps the API surface readable without pushing business logic out of the
central ``AuthService``.
"""

from fastapi import APIRouter

from .profile import router as profile_router
from .register_login import router as register_login_router
from .token import router as token_router


def build_router(*, prefix: str = "/auth") -> APIRouter:
    """Build one cohesive auth router for standalone or mounted execution."""

    router = APIRouter(prefix=prefix, tags=["auth"])
    router.include_router(register_login_router)
    router.include_router(token_router)
    router.include_router(profile_router)
    return router
