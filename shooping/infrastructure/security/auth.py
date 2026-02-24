"""Shopping cart auth utilities backed by shared auth module."""

from __future__ import annotations

import os
import sys
from pathlib import Path
from typing import Any, Dict, Optional

ROOT_DIR = Path(__file__).resolve().parents[3]
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from shared.security import AuthConfig, SharedAuth


_auth = SharedAuth(
    AuthConfig(
        jwt_secret_key=os.getenv("JWT_SECRET_KEY", ""),
        jwt_algorithm=os.getenv("JWT_ALGORITHM", "HS256"),
        jwt_expiration_hours=int(os.getenv("JWT_EXPIRATION_HOURS", "24")),
        api_key=os.getenv("API_KEY", ""),
        environment=os.getenv("ENVIRONMENT", os.getenv("FLASK_ENV", "development")),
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
    """Validate API key."""
    return _auth.verify_api_key(api_key)


def get_trace_id() -> str:
    """Get request trace id."""
    return _auth.get_trace_id()


def require_auth(func):
    """Require valid JWT auth for protected endpoints."""
    return _auth.require_auth(
        pass_user_in_kwargs=False,
        allow_api_key=False,
        unauthorized_message="Autenticacion requerida",
    )(func)
