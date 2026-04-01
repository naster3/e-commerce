import os
import secrets
import sys
from datetime import timedelta
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[2]
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from shared.security.secrets import get_secret, get_secret_strict


# Paths
# Keep sqlite files at service root (`login_jwt/`) instead of `login_jwt/core/`.
SERVICE_ROOT = Path(__file__).resolve().parent.parent
SQLITE_DEV = "sqlite:///" + str(SERVICE_ROOT / "todo_dev.db")
SQLITE_TEST = "sqlite:///" + str(SERVICE_ROOT / "todo_test.db")
SQLITE_PROD = "sqlite:///" + str(SERVICE_ROOT / "todo_prod.db")
POSTGRES_PROD = "postgresql+psycopg://postgres:postgres@localhost:5432/login_jwt"
DEFAULT_LOCAL_CORS_ORIGINS = (
    "http://localhost:5173",
    "http://127.0.0.1:5173",
    "http://localhost:4173",
    "http://127.0.0.1:4173",
)


def _app_env(default: str = "development") -> str:
    return (
        os.getenv("APP_ENV")
        or os.getenv("ENVIRONMENT")
        or default
    )


def _cors_origins(default: tuple[str, ...] = ()) -> list[str]:
    raw_value = os.getenv("CORS_ORIGINS", "")
    if not raw_value.strip():
        return list(default)

    return [origin.strip() for origin in raw_value.split(",") if origin.strip()]


class Config:
    """Base configuration with default settings."""
    ENV_NAME = "production"

    SECRET_KEY = get_secret_strict(
        'SECRET_KEY',
        default_dev="",
        environment=_app_env("development"),
    )
    JWT_SECRET_KEY = get_secret_strict(
        'JWT_SECRET_KEY',
        default_dev=get_secret('JWT_SECRET', default=""),
        environment=_app_env("development"),
    )

    BCRYPT_LOG_ROUNDS = 12
    JWT_ACCESS_TOKEN_EXPIRES = timedelta(hours=1)
    JWT_REFRESH_TOKEN_EXPIRES = timedelta(days=30)
    JWT_ALGORITHM = 'HS256'
    SQLALCHEMY_ECHO = False
    HOST = os.getenv("APP_HOST", os.getenv("HOST", "127.0.0.1"))
    PORT = int(os.getenv("APP_PORT", os.getenv("PORT", "5000")))
    CORS_ORIGINS = _cors_origins()

    @staticmethod
    def validate_config():
        """Validate critical configuration values."""
        errors = []

        if not Config.SECRET_KEY:
            errors.append("SECRET_KEY environment variable is required")

        if not Config.JWT_SECRET_KEY:
            errors.append("JWT_SECRET_KEY environment variable is required")

        if Config.SECRET_KEY == "open sesame":
            errors.append("SECRET_KEY must be changed from default value")

        if errors:
            raise ValueError(
                "Configuration validation failed:\n" + "\n".join(f"- {e}" for e in errors)
            )


class DevelopmentConfig(Config):
    """Development configuration with debug features enabled."""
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
        'SECRET_KEY',
        default_dev='dev-secret-key-' + secrets.token_hex(16),
        environment='development',
    )
    JWT_SECRET_KEY = get_secret_strict(
        'JWT_SECRET_KEY',
        default_dev='dev-jwt-secret-' + secrets.token_hex(16),
        environment='development',
    )
    
    @staticmethod
    def validate_config():
        """Development doesn't require strict validation."""
        pass


class TestingConfig(Config):
    """Testing configuration for unit and integration tests."""
    ENV_NAME = "testing"
    TESTING = True
    DEBUG = True

    BCRYPT_LOG_ROUNDS = 4
    JWT_ACCESS_TOKEN_EXPIRES = timedelta(minutes=5)
    JWT_REFRESH_TOKEN_EXPIRES = timedelta(minutes=10)
    SQLALCHEMY_DATABASE_URI = SQLITE_TEST
    CORS_ORIGINS = _cors_origins(DEFAULT_LOCAL_CORS_ORIGINS)

    SECRET_KEY = 'test-secret-key-with-min-32-bytes-length'
    JWT_SECRET_KEY = 'test-jwt-secret-key-with-min-32-bytes'

    @staticmethod
    def validate_config():
        """Testing doesn't require strict validation."""
        pass


class ProductionConfig(Config):
    """Production configuration with enhanced security."""
    ENV_NAME = "production"
    DEBUG = False
    TESTING = False

    BCRYPT_LOG_ROUNDS = 13
    JWT_ACCESS_TOKEN_EXPIRES = timedelta(hours=1)
    JWT_REFRESH_TOKEN_EXPIRES = timedelta(days=30)
    SQLALCHEMY_DATABASE_URI = os.getenv("DATABASE_URL", POSTGRES_PROD)
    CORS_ORIGINS = _cors_origins()

    @staticmethod
    def validate_config():
        """Strict validation for production environment."""
        Config.validate_config()


# Configuration dictionary
ENV_CONFIG_DICT = {
    'development': DevelopmentConfig,
    'testing': TestingConfig,
    'production': ProductionConfig,
}


def get_config(config_name=None):
    """
    Retrieve environment configuration settings.
    
    Args:
        config_name (str): Configuration environment name.
                          Defaults to APP_ENV/ENVIRONMENT or 'production'.
    
    Returns:
        Config: Configuration class for the specified environment.
    """
    if config_name is None:
        config_name = _app_env("production")
    
    config_class = ENV_CONFIG_DICT.get(config_name, ProductionConfig)
    
    # Validate configuration before returning
    config_class.validate_config()
    
    return config_class
