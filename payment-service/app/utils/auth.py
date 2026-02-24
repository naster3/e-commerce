"""
Payment service auth utilities backed by shared monolith auth module.
"""

from __future__ import annotations

import sys
from pathlib import Path
from typing import Any, Dict, Optional

from ..config import settings

ROOT_DIR = Path(__file__).resolve().parents[3]
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from shared.security import AuthConfig, SharedAuth


_auth = SharedAuth(
    AuthConfig(
        jwt_secret_key=settings.JWT_SECRET_KEY,
        jwt_algorithm=settings.JWT_ALGORITHM,
        jwt_expiration_hours=settings.JWT_EXPIRATION_HOURS,
        api_key=settings.API_KEY,
        environment=settings.ENVIRONMENT,
    ),
    logger_name=__name__,
)


def generate_jwt(
    user_id: str, additional_claims: Optional[Dict[str, Any]] = None
) -> str:
    """Generate a JWT token."""
    return _auth.generate_jwt(user_id, additional_claims)


def verify_jwt(token: str) -> Optional[Dict[str, Any]]:
    """Validate and decode a JWT token."""
    return _auth.verify_jwt(token)


def verify_api_key(api_key: str) -> bool:
    """Validate API key using shared auth rules."""
    return _auth.verify_api_key(api_key)


def get_auth_token() -> Optional[str]:
    """Extract auth token from request headers."""
    return _auth.get_auth_token()


def get_trace_id() -> str:
    """Get request trace id."""
    return _auth.get_trace_id()


def require_auth(f):
    """Decorator that requires valid JWT authentication."""
    return _auth.require_auth(
        pass_user_in_kwargs=False,
        allow_api_key=False,
        unauthorized_message="Autenticacion requerida",
    )(f)


def require_roles(*roles):
    """Decorator that requires at least one role in JWT payload."""
    return _auth.require_roles(*roles)
