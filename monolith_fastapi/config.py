"""Environment helpers for the monolith FastAPI gateway."""

from __future__ import annotations

import os

DEFAULT_LOCAL_CORS_ORIGINS = [
    "http://localhost:5173",
    "http://127.0.0.1:5173",
    "http://localhost:4173",
    "http://127.0.0.1:4173",
]


def _split_csv(raw_value: str) -> list[str]:
    return [item.strip() for item in raw_value.split(",") if item.strip()]


def app_env(default: str = "development") -> str:
    return (os.getenv("APP_ENV") or os.getenv("ENVIRONMENT") or default).strip().lower()


def auth_env() -> str:
    return (os.getenv("MONOLITH_AUTH_ENV") or app_env("development")).strip().lower()


def should_eager_service_load() -> bool:
    raw_value = os.getenv("MONOLITH_EAGER_SERVICE_LOAD")
    if raw_value is not None:
        return raw_value.strip().lower() == "true"
    return app_env("development") == "production"


def should_strict_startup() -> bool:
    return os.getenv("MONOLITH_STRICT_STARTUP", "true").strip().lower() == "true"


def required_services(default_services: list[str]) -> list[str]:
    raw_value = os.getenv("MONOLITH_REQUIRED_SERVICES")
    if raw_value is None:
        return default_services
    return _split_csv(raw_value)


def health_cache_ttl_seconds() -> float:
    return float(os.getenv("MONOLITH_HEALTH_CACHE_TTL_SECONDS", "5"))


def cors_origins() -> list[str]:
    raw_value = os.getenv("CORS_ORIGINS", "")
    return _split_csv(raw_value) or list(DEFAULT_LOCAL_CORS_ORIGINS)

