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


class Config:
    """Base config."""

    _SERVICE_ROOT = Path(__file__).resolve().parent
    _SQLITE_DEV_URL = f"sqlite:///{(_SERVICE_ROOT / 'orders_dev.db').as_posix()}"
    _POSTGRES_DEFAULT_URL = "postgresql+psycopg://postgres:postgres@localhost:5432/orders_db"

    DATABASE_URL = os.getenv(
        "DATABASE_URL",
        _POSTGRES_DEFAULT_URL if os.getenv("FLASK_ENV", "development") == "production" else _SQLITE_DEV_URL,
    )

    JWT_SECRET = get_secret_strict(
        "JWT_SECRET",
        default_dev=get_secret("JWT_SECRET_KEY", default="dev-secret-key-change-in-production"),
        environment=os.getenv("FLASK_ENV", "development"),
    )
    JWT_ALGORITHM = os.getenv("JWT_ALGORITHM", "HS256")
    API_KEY = get_secret("API_KEY", default="")
    PAYMENT_PROVIDER = os.getenv("PAYMENT_PROVIDER", "mock")
    SHIPPING_PROVIDER = os.getenv("SHIPPING_PROVIDER", "mock")

    API_VERSION = "v1"
    API_TITLE = "Order Service API"
    API_DESCRIPTION = "API para gestion de ordenes de e-commerce"

    DEBUG = os.getenv("FLASK_DEBUG", "False").lower() == "true"
    HOST = os.getenv("FLASK_HOST", "0.0.0.0")
    PORT = int(os.getenv("FLASK_PORT", "5002"))
    CORS_ORIGINS = os.getenv("CORS_ORIGINS", "http://localhost:5173/order").split(",")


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
    env = os.getenv("FLASK_ENV", "development")
    return config_by_name.get(env, DevelopmentConfig)
