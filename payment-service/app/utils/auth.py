"""Payment service auth utilities backed by shared auth core."""

from __future__ import annotations

import sys
from pathlib import Path
from typing import Any, Dict, Optional

from ..config import settings

ROOT_DIR = Path(__file__).resolve().parents[3]
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from shared.security.core import AuthConfig, SharedAuth


_auth = SharedAuth(
    AuthConfig.from_env(environment=settings.ENVIRONMENT),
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


def get_trace_id() -> str:
    """Get request trace id."""
    from shared.http.asgi import generate_trace_id

    return generate_trace_id()
