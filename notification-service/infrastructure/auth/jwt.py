"""JWT/Auth wrappers backed by shared auth core."""

from __future__ import annotations

import sys
from pathlib import Path
from typing import Any, Dict, Optional

from config.settings import settings

ROOT_DIR = Path(__file__).resolve().parents[3]
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from shared.security.core import AuthConfig, SharedAuth


class JWTAuth:
    """
    JWT authentication handler.
    Keeps legacy methods but delegates logic to shared auth module.
    """

    def __init__(self):
        auth_config = AuthConfig.from_env(environment=settings.APP_ENV)
        if not auth_config.jwt_secret_key:
            auth_config.jwt_secret_key = settings.JWT_SECRET_KEY
        if not auth_config.jwt_public_key:
            auth_config.jwt_public_key = settings.JWT_PUBLIC_KEY
        if not auth_config.api_key:
            auth_config.api_key = settings.API_KEY
        if settings.JWT_ALGORITHM:
            auth_config.jwt_algorithm = settings.JWT_ALGORITHM

        self._auth = SharedAuth(
            auth_config,
            logger_name=__name__,
        )

    def decode_token(self, token: str) -> Optional[Dict[str, Any]]:
        """Decode and validate a JWT token."""
        return self._auth.verify_jwt(token)

    @property
    def auth(self) -> SharedAuth:
        """Expose shared auth helper for FastAPI dependencies."""
        return self._auth


# Global instance
jwt_auth = JWTAuth()
