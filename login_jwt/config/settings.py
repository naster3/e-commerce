"""Configuracion sensible al entorno para ``login_jwt``.

El servicio de autenticacion se usa de dos formas:

1. Como servicio standalone para desarrollo, pruebas o Docker.
2. Montado dentro del gateway monolitico del repo.

Toda la logica de entorno se concentra aqui para no repartir decisiones de
configuracion entre HTTP, seguridad, persistencia y bootstrap.
"""

from __future__ import annotations

import os
import secrets
import sys
import tempfile
from datetime import timedelta
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[2]
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from shared.security.secrets import get_secret, get_secret_strict

SERVICE_ROOT = Path(__file__).resolve().parents[1]
SQLITE_DEV = "sqlite:///" + str(SERVICE_ROOT / "todo_dev.db")
SQLITE_PROD = "sqlite:///" + str(SERVICE_ROOT / "todo_prod.db")
POSTGRES_PROD = "postgresql+psycopg://postgres:postgres@localhost:5432/login_jwt"

DEFAULT_LOCAL_CORS_ORIGINS = (
    "http://localhost:5173",
    "http://127.0.0.1:5173",
    "http://localhost:4173",
    "http://127.0.0.1:4173",
)


def _test_runtime_dir() -> Path:
    """Devuelve una carpeta temporal estable para artefactos de prueba.

    Las pruebas siguen usando SQLite en archivo para conservar un comportamiento
    parecido al runtime real, pero el archivo ya no vive dentro del arbol del
    servicio para evitar ruido en el repositorio.
    """

    runtime_dir = Path(tempfile.gettempdir()) / "login_jwt"
    runtime_dir.mkdir(parents=True, exist_ok=True)
    return runtime_dir


SQLITE_TEST = "sqlite:///" + str(_test_runtime_dir() / "todo_test.db")


def _app_env(default: str = "development") -> str:
    """Resuelve el entorno efectivo de la aplicacion."""

    return os.getenv("APP_ENV") or os.getenv("ENVIRONMENT") or default


def _cors_origins(default: tuple[str, ...] = ()) -> list[str]:
    raw_value = os.getenv("CORS_ORIGINS", "")
    if not raw_value.strip():
        return list(default)
    return [origin.strip() for origin in raw_value.split(",") if origin.strip()]


class Config:
    """Configuracion base compartida por todos los entornos."""

    ENV_NAME = "production"

    SECRET_KEY = get_secret_strict(
        "SECRET_KEY",
        default_dev="",
        environment=_app_env("development"),
    )
    JWT_SECRET_KEY = get_secret_strict(
        "JWT_SECRET_KEY",
        default_dev=get_secret("JWT_SECRET", default=""),
        environment=_app_env("development"),
    )

    BCRYPT_LOG_ROUNDS = 12
    JWT_ACCESS_TOKEN_EXPIRES = timedelta(hours=1)
    JWT_REFRESH_TOKEN_EXPIRES = timedelta(days=30)
    JWT_ALGORITHM = "HS256"
    SQLALCHEMY_ECHO = False
    HOST = os.getenv("APP_HOST", os.getenv("HOST", "127.0.0.1"))
    PORT = int(os.getenv("APP_PORT", os.getenv("PORT", "5000")))
    CORS_ORIGINS = _cors_origins()

    @staticmethod
    def validate_config() -> None:
        errors: list[str] = []

        if not Config.SECRET_KEY:
            errors.append("SECRET_KEY environment variable is required")
        if not Config.JWT_SECRET_KEY:
            errors.append("JWT_SECRET_KEY environment variable is required")
        if Config.SECRET_KEY == "open sesame":
            errors.append("SECRET_KEY must be changed from default value")

        if errors:
            raise ValueError(
                "Configuration validation failed:\n" + "\n".join(f"- {error}" for error in errors)
            )


class DevelopmentConfig(Config):
    """Configuracion local con bcrypt barato y CORS de desarrollo."""

    ENV_NAME = "development"
    DEBUG = True
    TESTING = False

    BCRYPT_LOG_ROUNDS = 4
    JWT_ACCESS_TOKEN_EXPIRES = timedelta(minutes=60)
    JWT_REFRESH_TOKEN_EXPIRES = timedelta(days=7)
    SQLALCHEMY_DATABASE_URI = os.getenv("DATABASE_URL", SQLITE_DEV)
    SQLALCHEMY_ECHO = True
    CORS_ORIGINS = _cors_origins(DEFAULT_LOCAL_CORS_ORIGINS)

    SECRET_KEY = get_secret_strict(
        "SECRET_KEY",
        default_dev="dev-secret-key-" + secrets.token_hex(16),
        environment="development",
    )
    JWT_SECRET_KEY = get_secret_strict(
        "JWT_SECRET_KEY",
        default_dev="dev-jwt-secret-" + secrets.token_hex(16),
        environment="development",
    )

    @staticmethod
    def validate_config() -> None:
        return None


class TestingConfig(Config):
    """Configuracion deterministica usada por pruebas unitarias e integracion."""

    ENV_NAME = "testing"
    TESTING = True
    DEBUG = True

    BCRYPT_LOG_ROUNDS = 4
    JWT_ACCESS_TOKEN_EXPIRES = timedelta(minutes=5)
    JWT_REFRESH_TOKEN_EXPIRES = timedelta(minutes=10)
    SQLALCHEMY_DATABASE_URI = SQLITE_TEST
    CORS_ORIGINS = _cors_origins(DEFAULT_LOCAL_CORS_ORIGINS)

    SECRET_KEY = "test-secret-key-with-min-32-bytes-length"
    JWT_SECRET_KEY = "test-jwt-secret-key-with-min-32-bytes"

    @staticmethod
    def validate_config() -> None:
        return None


class ProductionConfig(Config):
    """Configuracion de produccion con validaciones y defaults mas estrictos."""

    ENV_NAME = "production"
    DEBUG = False
    TESTING = False

    BCRYPT_LOG_ROUNDS = 13
    JWT_ACCESS_TOKEN_EXPIRES = timedelta(hours=1)
    JWT_REFRESH_TOKEN_EXPIRES = timedelta(days=30)
    SQLALCHEMY_DATABASE_URI = os.getenv("DATABASE_URL", POSTGRES_PROD)
    CORS_ORIGINS = _cors_origins()

    @staticmethod
    def validate_config() -> None:
        Config.validate_config()


ENV_CONFIG_DICT = {
    "development": DevelopmentConfig,
    "testing": TestingConfig,
    "production": ProductionConfig,
}


def get_config(config_name: str | None = None):
    """Devuelve la clase de configuracion que debe gobernar el runtime actual."""

    resolved_name = config_name or _app_env("production")
    config_class = ENV_CONFIG_DICT.get(resolved_name, ProductionConfig)
    config_class.validate_config()
    return config_class
