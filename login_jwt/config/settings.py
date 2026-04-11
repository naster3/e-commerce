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
import tempfile
from datetime import timedelta
from pathlib import Path

from shared.security.secrets import get_secret, get_secret_strict

SERVICE_ROOT = Path(__file__).resolve().parents[1]
# SQLite se mantiene como fallback local para desarrollo rapido y pruebas
# manuales del servicio fuera de Docker o Postgres.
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
    """Resolver el entorno efectivo de la aplicacion.

    Priorizamos ``APP_ENV`` porque es la variable mas especifica del servicio,
    pero seguimos aceptando ``ENVIRONMENT`` para convivir con el resto del repo
    y con tooling externo ya existente.
    """

    return os.getenv("APP_ENV") or os.getenv("ENVIRONMENT") or default


def _cors_origins(default: tuple[str, ...] = ()) -> list[str]:
    """Normalizar ``CORS_ORIGINS`` a una lista limpia de origenes."""

    raw_value = os.getenv("CORS_ORIGINS", "")
    if not raw_value.strip():
        return list(default)
    return [origin.strip() for origin in raw_value.split(",") if origin.strip()]


class Config:
    """Configuracion base compartida por todos los entornos.

    Esta clase define valores y contratos comunes. Cada entorno concreto solo
    sobreescribe lo que cambia de verdad: base de datos, expiracion de tokens,
    costo de bcrypt, CORS y validaciones estrictas.
    """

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
        """Validar que produccion no arranque con secretos ausentes o debiles."""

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
    """Configuracion local con bcrypt barato y CORS de desarrollo.

    Aqui priorizamos velocidad de arranque y facilidad de uso local: secretos
    de desarrollo, SQLite por defecto y costo bajo de hash para no ralentizar
    pruebas manuales.
    """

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
    """Configuracion deterministica usada por pruebas unitarias e integracion.

    Los secretos y expiraciones se fijan a valores estables para que la suite
    sea reproducible y no dependa de variables externas del entorno.
    """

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
    """Configuracion de produccion con validaciones y defaults mas estrictos.

    Produccion usa costos de hash mas altos, expiraciones reales y obliga a
    pasar por ``validate_config()`` para no arrancar con secretos inseguros.
    """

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
    """Devolver la clase de configuracion que debe gobernar el runtime actual.

    Retornamos la clase, no una instancia, para mantener el estilo historico
    del servicio y permitir que otras capas lean atributos de configuracion de
    forma simple.
    """

    resolved_name = config_name or _app_env("production")
    config_class = ENV_CONFIG_DICT.get(resolved_name, ProductionConfig)
    config_class.validate_config()
    return config_class
