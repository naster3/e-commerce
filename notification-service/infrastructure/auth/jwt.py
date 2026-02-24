"""JWT/Auth wrappers backed by shared monolith auth utilities."""

from __future__ import annotations

import sys
from functools import wraps
from pathlib import Path
from typing import Any, Dict, Optional

from flask import jsonify
from config.settings import settings

ROOT_DIR = Path(__file__).resolve().parents[3]
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from shared.security import AuthConfig, SharedAuth


class JWTAuth:
    """
    JWT authentication handler.
    Keeps legacy methods but delegates logic to shared auth module.
    """

    def __init__(self):
        auth_config = AuthConfig.from_env(environment=settings.FLASK_ENV)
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

    def get_token_from_request(self) -> Optional[str]:
        """Extract token from Authorization header."""
        return self._auth.get_auth_token()

    def get_current_user(self) -> Optional[Dict[str, Any]]:
        """Get current user payload from JWT token."""
        token = self.get_token_from_request()
        if not token:
            return None
        return self.decode_token(token)

    @property
    def auth(self) -> SharedAuth:
        """Expose shared auth helper for decorators."""
        return self._auth


# Global instance
jwt_auth = JWTAuth()


def require_auth(f):
    """Decorator to require valid JWT auth and inject current_user."""
    return jwt_auth.auth.require_auth(
        pass_user_in_kwargs=True,
        allow_api_key=False,
        unauthorized_message="Unauthorized",
    )(f)


def optional_auth(f):
    """Decorator to inject current_user when token is valid."""
    return jwt_auth.auth.optional_auth(pass_user_in_kwargs=True)(f)


def require_role(role: str):
    """Decorator to require a specific role."""
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            user = jwt_auth.get_current_user()
            if not user:
                return jsonify({'error': 'Unauthorized'}), 401

            user_roles = user.get('roles', [])
            if role not in user_roles:
                return jsonify({'error': 'Forbidden'}), 403

            kwargs['current_user'] = user
            return f(*args, **kwargs)

        return decorated_function

    return decorator
