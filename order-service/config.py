"""Application configuration for order-service."""

import os
import sys
from pathlib import Path

from dotenv import load_dotenv

ROOT_DIR = Path(__file__).resolve().parents[1]
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from shared.security.secrets import get_secret, get_secret_strict


load_dotenv()

DEFAULT_CORS_ORIGINS = ",".join(
    [
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://localhost:4173",
        "http://127.0.0.1:4173",
    ]
)


def _app_env(default: str = "development") -> str:
    return (
        os.getenv("APP_ENV")
        or os.getenv("ENVIRONMENT")
        or default
    )


class Config:
    """Base config."""

    _SERVICE_ROOT = Path(__file__).resolve().parent
    _SQLITE_DEV_URL = f"sqlite:///{(_SERVICE_ROOT / 'orders_dev.db').as_posix()}"
    _POSTGRES_DEFAULT_URL = "postgresql+psycopg://postgres:postgres@localhost:5432/orders_db"

    DATABASE_URL = os.getenv(
        "DATABASE_URL",
        _POSTGRES_DEFAULT_URL if _app_env("development") == "production" else _SQLITE_DEV_URL,
    )

    JWT_SECRET = get_secret_strict(
        "JWT_SECRET",
        default_dev=get_secret("JWT_SECRET_KEY", default="dev-secret-key-change-in-production"),
        environment=_app_env("development"),
    )
    JWT_ALGORITHM = os.getenv("JWT_ALGORITHM", "HS256")
    API_KEY = get_secret("API_KEY", default="")
    PAYMENT_PROVIDER = os.getenv("PAYMENT_PROVIDER", "mock")
    SHIPPING_PROVIDER = os.getenv("SHIPPING_PROVIDER", "mock")

    API_VERSION = "v1"
    API_TITLE = "Order Service API"
    API_DESCRIPTION = "API para gestion de ordenes de e-commerce"

    DEBUG = os.getenv("APP_DEBUG", os.getenv("DEBUG", "False")).lower() == "true"
    HOST = os.getenv("APP_HOST", os.getenv("HOST", "127.0.0.1"))
    PORT = int(os.getenv("APP_PORT", os.getenv("PORT", "5002")))
    CORS_ORIGINS = os.getenv("CORS_ORIGINS", DEFAULT_CORS_ORIGINS).split(",")


class DevelopmentConfig(Config):
    DEBUG = True


class ProductionConfig(Config):
    DEBUG = False


config_by_name = {
    "development": DevelopmentConfig,
    "production": ProductionConfig,
    "default": DevelopmentConfig,
}


def get_config():
    """Get config class by environment."""
    env = _app_env("development")
    return config_by_name.get(env, DevelopmentConfig)
