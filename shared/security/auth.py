"""Reusable auth utilities for modular services in the monolith."""

from __future__ import annotations

import logging
import uuid
from dataclasses import dataclass
from datetime import datetime, timedelta, UTC
from functools import wraps
from typing import Any, Callable, Dict, Optional

import jwt
from flask import g, jsonify, request


@dataclass
class AuthConfig:
    """Authentication configuration consumed by SharedAuth."""

    jwt_secret_key: str = ""
    jwt_public_key: str = ""
    jwt_algorithm: str = "HS256"
    jwt_expiration_hours: int = 24
    api_key: str = ""
    environment: str = "development"


class SharedAuth:
    """Auth helper with JWT + API key support."""

    def __init__(self, config: AuthConfig, logger_name: Optional[str] = None):
        self.config = config
        self.logger = logging.getLogger(logger_name or __name__)

    def generate_jwt(
        self, user_id: str, additional_claims: Optional[Dict[str, Any]] = None
    ) -> str:
        """Generate a JWT token using configured secret."""
        payload: Dict[str, Any] = {
            "user_id": user_id,
            "exp": datetime.now(UTC) + timedelta(hours=self.config.jwt_expiration_hours),
            "iat": datetime.now(UTC),
            "jti": str(uuid.uuid4()),
        }
        if additional_claims:
            payload.update(additional_claims)

        if not self.config.jwt_secret_key:
            raise ValueError("JWT secret key is not configured")

        return jwt.encode(
            payload,
            self.config.jwt_secret_key,
            algorithm=self.config.jwt_algorithm,
        )

    def verify_jwt(self, token: str) -> Optional[Dict[str, Any]]:
        """Decode and validate a JWT token."""
        normalized = self._normalize_token(token)
        if not normalized:
            return None

        key = self._jwt_decode_key()
        if not key:
            self.logger.warning("JWT key is not configured")
            return None

        try:
            return jwt.decode(
                normalized,
                key,
                algorithms=[self.config.jwt_algorithm],
            )
        except jwt.ExpiredSignatureError:
            self.logger.warning("JWT token expired")
            return None
        except jwt.InvalidTokenError as exc:
            self.logger.warning("Invalid JWT token: %s", exc)
            return None
        except Exception as exc:  # pragma: no cover - defensive
            self.logger.error("Unexpected JWT decode error: %s", exc)
            return None

    def verify_api_key(self, api_key: Optional[str]) -> bool:
        """Validate an API key."""
        if not api_key:
            return False
        configured_api_key = (self.config.api_key or "").strip()
        if not configured_api_key:
            self.logger.warning("API key auth attempted but API_KEY is not configured")
            return False
        return api_key == configured_api_key

    def get_auth_token(self) -> Optional[str]:
        """Extract token from Authorization header."""
        auth_header = request.headers.get("Authorization")
        if not auth_header:
            return None
        return self._normalize_token(auth_header)

    def get_trace_id(self) -> str:
        """Get request trace id from header or create one."""
        trace_id = getattr(g, "trace_id", None)
        if trace_id:
            return trace_id

        trace_id = request.headers.get("X-Trace-ID")
        if trace_id:
            g.trace_id = trace_id
            return trace_id

        trace_id = f"TRC-{uuid.uuid4().hex[:16].upper()}"
        g.trace_id = trace_id
        return trace_id

    def require_auth(
        self,
        *,
        pass_user_in_kwargs: bool = False,
        allow_api_key: bool = False,
        unauthorized_message: str = "Unauthorized",
    ) -> Callable[[Callable[..., Any]], Callable[..., Any]]:
        """Build decorator that enforces authentication."""

        def decorator(func: Callable[..., Any]) -> Callable[..., Any]:
            @wraps(func)
            def wrapped(*args: Any, **kwargs: Any) -> Any:
                trace_id = self.get_trace_id()
                token = self.get_auth_token()
                jwt_payload = self.verify_jwt(token) if token else None

                if jwt_payload:
                    self._attach_context(jwt_payload, trace_id)
                    if pass_user_in_kwargs:
                        kwargs["current_user"] = jwt_payload
                    return func(*args, **kwargs)

                if allow_api_key:
                    api_key_header = request.headers.get("X-API-Key")
                    if self.verify_api_key(api_key_header):
                        system_user = {"user_id": "system", "roles": ["service"]}
                        self._attach_context(system_user, trace_id)
                        if pass_user_in_kwargs:
                            kwargs["current_user"] = system_user
                        return func(*args, **kwargs)

                self.logger.warning("[%s] Unauthorized request", trace_id)
                return (
                    jsonify(
                        {
                            "error": "UNAUTHORIZED",
                            "message": unauthorized_message,
                            "trace_id": trace_id,
                        }
                    ),
                    401,
                )

            return wrapped

        return decorator

    def optional_auth(
        self,
        *,
        pass_user_in_kwargs: bool = True,
    ) -> Callable[[Callable[..., Any]], Callable[..., Any]]:
        """Build decorator that injects user when token is valid."""

        def decorator(func: Callable[..., Any]) -> Callable[..., Any]:
            @wraps(func)
            def wrapped(*args: Any, **kwargs: Any) -> Any:
                token = self.get_auth_token()
                jwt_payload = self.verify_jwt(token) if token else None
                if jwt_payload:
                    self._attach_context(jwt_payload, self.get_trace_id())
                if pass_user_in_kwargs:
                    kwargs["current_user"] = jwt_payload
                return func(*args, **kwargs)

            return wrapped

        return decorator

    def require_roles(self, *roles: str) -> Callable[[Callable[..., Any]], Callable[..., Any]]:
        """Build decorator that checks user roles from JWT token."""

        def decorator(func: Callable[..., Any]) -> Callable[..., Any]:
            @wraps(func)
            def wrapped(*args: Any, **kwargs: Any) -> Any:
                token = self.get_auth_token()
                if not token:
                    return jsonify({"error": "UNAUTHORIZED", "message": "Token required"}), 401

                payload = self.verify_jwt(token)
                if not payload:
                    return jsonify({"error": "UNAUTHORIZED", "message": "Invalid token"}), 401

                user_roles = payload.get("roles", [])
                if not any(role in user_roles for role in roles):
                    return (
                        jsonify(
                            {
                                "error": "FORBIDDEN",
                                "message": "Insufficient permissions",
                            }
                        ),
                        403,
                    )
                return func(*args, **kwargs)

            return wrapped

        return decorator

    def require_role(self, role: str) -> Callable[[Callable[..., Any]], Callable[..., Any]]:
        """Build decorator that checks a single role."""
        return self.require_roles(role)

    def _jwt_decode_key(self) -> str:
        algorithm = self.config.jwt_algorithm.upper()
        if algorithm.startswith("RS"):
            return self.config.jwt_public_key
        if algorithm.startswith("HS"):
            return self.config.jwt_secret_key
        return self.config.jwt_public_key or self.config.jwt_secret_key

    @staticmethod
    def _normalize_token(raw_token: Optional[str]) -> Optional[str]:
        if not raw_token:
            return None
        parts = raw_token.split()
        if len(parts) == 2 and parts[0].lower() == "bearer":
            return parts[1]
        if len(parts) == 1:
            return parts[0]
        return None

    @staticmethod
    def _attach_context(payload: Dict[str, Any], trace_id: str) -> None:
        g.trace_id = trace_id
        g.current_user = payload
        g.user_id = payload.get("user_id") or payload.get("sub")
