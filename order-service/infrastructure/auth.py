"""Order service auth utilities backed by shared monolith auth module."""

from __future__ import annotations

import os
import sys
from pathlib import Path
from typing import Any, Dict, Optional

from config import get_config

ROOT_DIR = Path(__file__).resolve().parents[2]
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from shared.security import AuthConfig, SharedAuth


_config = get_config()
_auth_config = AuthConfig.from_env(environment=os.getenv("FLASK_ENV", "development"))
if not _auth_config.jwt_secret_key:
    _auth_config.jwt_secret_key = _config.JWT_SECRET
if not _auth_config.api_key:
    _auth_config.api_key = _config.API_KEY
if _config.JWT_ALGORITHM:
    _auth_config.jwt_algorithm = _config.JWT_ALGORITHM

_auth = SharedAuth(
    _auth_config,
    logger_name=__name__,
)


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


def generate_jwt(
    user_id: str, additional_claims: Optional[Dict[str, Any]] = None
) -> str:
    """Generate a JWT token for tests/internal tooling."""
    return _auth.generate_jwt(user_id, additional_claims)
