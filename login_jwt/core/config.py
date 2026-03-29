import os
import secrets
import sys
from pathlib import Path
from datetime import timedelta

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


def _app_env(default: str = "development") -> str:
    return (
        os.getenv("APP_ENV")
        or os.getenv("ENVIRONMENT")
        or default
    )


class Config:
    """Base configuration with default settings."""
    ENV_NAME = "production"
    
    # Security Keys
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
    
    # Password Hashing
    BCRYPT_LOG_ROUNDS = 12
    
    # JWT Configuration
    JWT_TOKEN_LOCATION = ['headers']
    JWT_HEADER_NAME = 'Authorization'
    JWT_HEADER_TYPE = 'Bearer'
    JWT_ACCESS_TOKEN_EXPIRES = timedelta(hours=1)
    JWT_REFRESH_TOKEN_EXPIRES = timedelta(days=30)
    JWT_ALGORITHM = 'HS256'
    JWT_ERROR_MESSAGE_KEY = 'message'
    JWT_IDENTITY_CLAIM = 'sub'
    JWT_DECODE_ALGORITHMS = ['HS256']
    # Legacy token expiration (deprecated - use JWT_ACCESS_TOKEN_EXPIRES)
    TOKEN_EXPIRE_HOURS = 1
    TOKEN_EXPIRE_MINUTES = 0
    
    # Database
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SQLALCHEMY_ECHO = False
    
    # Runtime / JSON behavior
    HOST = os.getenv("APP_HOST", os.getenv("HOST", "127.0.0.1"))
    PORT = int(os.getenv("APP_PORT", os.getenv("PORT", "5000")))
    PRESERVE_CONTEXT_ON_EXCEPTION = False
    JSON_SORT_KEYS = False
    
    # Swagger/API Documentation
    SWAGGER_UI_DOC_EXPANSION = "list"
    RESTX_MASK_SWAGGER = False
    RESTX_VALIDATE = True
    
    # Pagination
    ITEMS_PER_PAGE = 10
    MAX_ITEMS_PER_PAGE = 100
    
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
    
    # More lenient security for development
    BCRYPT_LOG_ROUNDS = 4
    JWT_ACCESS_TOKEN_EXPIRES = timedelta(minutes=60)
    JWT_REFRESH_TOKEN_EXPIRES = timedelta(days=7)
    
    # Legacy
    TOKEN_EXPIRE_MINUTES = 60
    TOKEN_EXPIRE_HOURS = 0
    
    # Database
    SQLALCHEMY_DATABASE_URI = os.getenv("DATABASE_URL", SQLITE_DEV)
    SQLALCHEMY_ECHO = True  # Log SQL queries in development
    
    # Default keys for development (NEVER use in production)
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
    
    # Fast hashing for tests
    BCRYPT_LOG_ROUNDS = 4
    
    # Short-lived tokens for testing
    JWT_ACCESS_TOKEN_EXPIRES = timedelta(minutes=5)
    JWT_REFRESH_TOKEN_EXPIRES = timedelta(minutes=10)
    
    # Legacy
    TOKEN_EXPIRE_MINUTES = 5
    TOKEN_EXPIRE_HOURS = 0
    
    # In-memory database for tests
    SQLALCHEMY_DATABASE_URI = SQLITE_TEST
    
    # Disable CSRF for testing
    WTF_CSRF_ENABLED = False
    
    # Test keys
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
    
    # Strong security settings
    BCRYPT_LOG_ROUNDS = 13
    JWT_ACCESS_TOKEN_EXPIRES = timedelta(hours=1)
    JWT_REFRESH_TOKEN_EXPIRES = timedelta(days=30)
    
    # Legacy
    TOKEN_EXPIRE_HOURS = 1
    TOKEN_EXPIRE_MINUTES = 0
    
    # Database
    SQLALCHEMY_DATABASE_URI = os.getenv("DATABASE_URL", POSTGRES_PROD)
    
    # Production runtime settings
    PRESERVE_CONTEXT_ON_EXCEPTION = True
    
    # Security Headers
    SESSION_COOKIE_SECURE = True
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = 'Lax'
    
    # Force validation in production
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
