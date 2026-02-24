"""Reusable auth utilities for modular services in the monolith."""

from __future__ import annotations

import logging
import os
import uuid
from dataclasses import dataclass, field
from datetime import datetime, timedelta, UTC
from functools import wraps
from typing import Any, Callable, Dict, List, Optional

import jwt
from flask import g, jsonify, request

from .secrets import get_secret, get_secret_json, secrets_strict_mode


@dataclass
class AuthConfig:
    """Authentication configuration consumed by SharedAuth."""

    jwt_secret_key: str = ""
    jwt_public_key: str = ""
    jwt_algorithm: str = "HS256"
    jwt_expiration_hours: int = 24
    api_key: str = ""
    environment: str = "development"
    jwt_active_kid: str = ""
    jwt_signing_keys: Dict[str, str] = field(default_factory=dict)
    jwt_verification_keys: Dict[str, str] = field(default_factory=dict)

    @classmethod
    def from_env(
        cls,
        *,
        prefix: str = "",
        environment: Optional[str] = None,
    ) -> "AuthConfig":
        """Build auth config from environment + centralized secret manager."""
        env = os.getenv
        key = lambda name: f"{prefix}{name}"
        resolved_env = environment or env(key("ENVIRONMENT"), env(key("FLASK_ENV"), "development"))

        jwt_secret_key = get_secret(
            key("JWT_SECRET_KEY"),
            default=get_secret(key("JWT_SECRET"), default=""),
        )
        jwt_public_key = get_secret(key("JWT_PUBLIC_KEY"), default="")
        api_key = get_secret(key("API_KEY"), default="")
        jwt_signing_keys = get_secret_json(key("JWT_SIGNING_KEYS_JSON"), default={})
        jwt_verification_keys = get_secret_json(key("JWT_VERIFICATION_KEYS_JSON"), default={})

        expiration_raw = env(key("JWT_EXPIRATION_HOURS"), "24")
        try:
            jwt_expiration_hours = int(expiration_raw)
        except (TypeError, ValueError):
            jwt_expiration_hours = 24

        config = cls(
            jwt_secret_key=jwt_secret_key,
            jwt_public_key=jwt_public_key,
            jwt_algorithm=env(key("JWT_ALGORITHM"), "HS256"),
            jwt_expiration_hours=jwt_expiration_hours,
            api_key=api_key,
            environment=resolved_env,
            jwt_active_kid=env(key("JWT_ACTIVE_KID"), ""),
            jwt_signing_keys=jwt_signing_keys,
            jwt_verification_keys=jwt_verification_keys,
        )
        if secrets_strict_mode(resolved_env):
            config._validate_required_key_material()
        return config

    def _validate_required_key_material(self) -> None:
        has_signing_ring = any(self.jwt_signing_keys.values())
        has_verify_ring = any(self.jwt_verification_keys.values())
        has_secret = bool(self.jwt_secret_key)
        has_public = bool(self.jwt_public_key)
        algorithm = self.jwt_algorithm.upper()

        if algorithm.startswith("HS"):
            if not (has_secret or has_signing_ring):
                raise ValueError(
                    "Missing JWT key material for HS algorithm. "
                    "Set JWT_SECRET_KEY/JWT_SECRET or JWT_SIGNING_KEYS_JSON."
                )
            return

        if algorithm.startswith("RS"):
            if not (has_public or has_verify_ring or has_secret):
                raise ValueError(
                    "Missing JWT verification key for RS algorithm. "
                    "Set JWT_PUBLIC_KEY or JWT_VERIFICATION_KEYS_JSON."
                )
            return

        if not (has_secret or has_public or has_signing_ring or has_verify_ring):
            raise ValueError(
                "Missing JWT key material. Set JWT_SECRET_KEY/JWT_PUBLIC_KEY "
                "or keyring JSON secrets."
            )


class SharedAuth:
    """Auth helper with JWT + API key support."""

    def __init__(self, config: AuthConfig, logger_name: Optional[str] = None):
        self.config = config
        self.logger = logging.getLogger(logger_name or __name__)

    def generate_jwt(
        self, user_id: str, additional_claims: Optional[Dict[str, Any]] = None
    ) -> str:
        """Generate a JWT token using configured secret."""
        kid = self._resolve_active_kid()
        signing_key = self._jwt_signing_key(kid)
        if not signing_key:
            raise ValueError("JWT signing key is not configured")

        payload: Dict[str, Any] = {
            "user_id": user_id,
            "exp": datetime.now(UTC) + timedelta(hours=self.config.jwt_expiration_hours),
            "iat": datetime.now(UTC),
            "jti": str(uuid.uuid4()),
        }
        if additional_claims:
            payload.update(additional_claims)

        return jwt.encode(
            payload,
            signing_key,
            algorithm=self.config.jwt_algorithm,
            headers={"kid": kid} if kid else None,
        )

    def verify_jwt(self, token: str) -> Optional[Dict[str, Any]]:
        """Decode and validate a JWT token."""
        normalized = self._normalize_token(token)
        if not normalized:
            return None

        decode_keys = self._jwt_decode_keys(normalized)
        if not decode_keys:
            self.logger.warning("JWT key is not configured")
            return None

        last_error: Optional[Exception] = None
        for key in decode_keys:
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
                last_error = exc
                continue
            except Exception as exc:  # pragma: no cover - defensive
                self.logger.error("Unexpected JWT decode error: %s", exc)
                return None

        if last_error:
            self.logger.warning("Invalid JWT token: %s", last_error)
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

    def _jwt_decode_keys(self, token: str) -> List[str]:
        token_kid = self._token_kid(token)
        keyring = self._jwt_verification_keyring()

        if token_kid and token_kid in keyring:
            return [keyring[token_kid]]

        ordered = list(keyring.values())
        if token_kid:
            self.logger.warning("JWT token kid '%s' not found in keyring", token_kid)
        return [key for key in ordered if key]

    def _jwt_signing_key(self, kid: str) -> str:
        keyring = self._jwt_signing_keyring()
        if kid and kid in keyring:
            return keyring[kid]

        if keyring:
            return next(iter(keyring.values()))

        algorithm = self.config.jwt_algorithm.upper()
        if algorithm.startswith("HS"):
            return self.config.jwt_secret_key
        return self.config.jwt_secret_key or self.config.jwt_public_key

    def _resolve_active_kid(self) -> str:
        if self.config.jwt_active_kid:
            return self.config.jwt_active_kid
        keyring = self._jwt_signing_keyring()
        if keyring:
            return next(iter(keyring.keys()))
        return ""

    def _jwt_signing_keyring(self) -> Dict[str, str]:
        keyring = dict(self.config.jwt_signing_keys)
        if self.config.jwt_secret_key:
            fallback_kid = self.config.jwt_active_kid or "default"
            keyring.setdefault(fallback_kid, self.config.jwt_secret_key)
        return {kid: key for kid, key in keyring.items() if key}

    def _jwt_verification_keyring(self) -> Dict[str, str]:
        keyring = dict(self.config.jwt_verification_keys)
        algorithm = self.config.jwt_algorithm.upper()

        if algorithm.startswith("RS"):
            if self.config.jwt_public_key:
                keyring.setdefault(self.config.jwt_active_kid or "default", self.config.jwt_public_key)
            elif self.config.jwt_secret_key:
                keyring.setdefault(self.config.jwt_active_kid or "default", self.config.jwt_secret_key)
        else:
            for kid, key in self._jwt_signing_keyring().items():
                keyring.setdefault(kid, key)
        return {kid: key for kid, key in keyring.items() if key}

    @staticmethod
    def _token_kid(token: str) -> str:
        try:
            header = jwt.get_unverified_header(token)
        except jwt.InvalidTokenError:
            return ""
        kid = header.get("kid")
        if kid is None:
            return ""
        return str(kid)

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
