"""Centralized payment-service settings."""

import os
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Optional

ROOT_DIR = Path(__file__).resolve().parents[3]
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from shared.security.secrets import get_secret, get_secret_strict

DEFAULT_CORS_ORIGINS = ",".join(
    [
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://localhost:4173",
        "http://127.0.0.1:4173",
    ]
)


@dataclass
class DatabaseConfig:
    """Database configuration."""

    url: str
    pool_size: int = 10
    max_overflow: int = 20
    pool_recycle: int = 3600
    pool_timeout: int = 30
    connect_timeout: int = 10
    echo: bool = False


@dataclass
class StripeConfig:
    """Stripe configuration."""

    secret_key: str
    publishable_key: str
    webhook_secret: str
    api_version: str = "2023-10-16"


@dataclass
class AzulConfig:
    """Azul configuration."""

    merchant_id: str
    merchant_name: str
    merchant_type: str
    currency_code: str
    auth_key: str
    api_url: str
    api_version: str = "1.0"


class Settings:
    """Main application settings."""

    APP_NAME: str = os.getenv("APP_NAME", "Payment Service")
    APP_VERSION: str = os.getenv("APP_VERSION", "1.0.0")
    ENVIRONMENT: str = os.getenv("ENVIRONMENT", "development")
    DEBUG: bool = os.getenv("DEBUG", "False").lower() == "true"
    PORT: int = int(os.getenv("PORT", "5000"))

    SECRET_KEY: str = get_secret_strict(
        "SECRET_KEY",
        default_dev="change-this-in-production",
        environment=os.getenv("ENVIRONMENT", "development"),
    )
    JWT_SECRET_KEY: str = get_secret_strict(
        "JWT_SECRET_KEY",
        default_dev=get_secret("JWT_SECRET", default="change-this-jwt-secret"),
        environment=os.getenv("ENVIRONMENT", "development"),
    )
    JWT_ALGORITHM: str = "HS256"
    JWT_EXPIRATION_HOURS: int = 24
    API_KEY: str = get_secret("API_KEY", default="")
    ENFORCE_IDEMPOTENCY: bool = os.getenv("ENFORCE_IDEMPOTENCY", "true").lower() == "true"

    _IS_DEVELOPMENT: bool = ENVIRONMENT.lower() == "development"
    MONOLITH_INTERNAL_BASE_URL: str = os.getenv("MONOLITH_INTERNAL_BASE_URL", "http://localhost:5000")
    ENABLE_MOCK_GATEWAY: bool = os.getenv(
        "ENABLE_MOCK_GATEWAY",
        "true" if _IS_DEVELOPMENT else "false",
    ).lower() == "true"

    CORS_ORIGINS: list[str] = os.getenv("CORS_ORIGINS", DEFAULT_CORS_ORIGINS).split(",")

    @property
    def database(self) -> DatabaseConfig:
        service_root = Path(__file__).resolve().parents[2]
        default_sqlite_url = f"sqlite:///{(service_root / 'payment_service_dev.db').as_posix()}"
        default_postgres_url = "postgresql+psycopg://user:password@localhost:5432/payment_service"
        default_url = default_postgres_url if self.ENVIRONMENT.lower() == "production" else default_sqlite_url
        is_prod = self.ENVIRONMENT.lower() == "production"
        return DatabaseConfig(
            url=os.getenv("DATABASE_URL", default_url),
            pool_size=int(os.getenv("DB_POOL_SIZE", "20" if is_prod else "10")),
            max_overflow=int(os.getenv("DB_MAX_OVERFLOW", "40" if is_prod else "20")),
            pool_recycle=int(os.getenv("DB_POOL_RECYCLE", "1800" if is_prod else "3600")),
            pool_timeout=int(os.getenv("DB_POOL_TIMEOUT", "30")),
            connect_timeout=int(os.getenv("DB_CONNECT_TIMEOUT", "5" if is_prod else "10")),
            echo=self.DEBUG,
        )

    @property
    def stripe(self) -> Optional[StripeConfig]:
        secret_key = get_secret("STRIPE_SECRET_KEY", default="")
        if not secret_key:
            return None

        return StripeConfig(
            secret_key=secret_key,
            publishable_key=get_secret("STRIPE_PUBLISHABLE_KEY", default=""),
            webhook_secret=get_secret("STRIPE_WEBHOOK_SECRET", default=""),
            api_version=os.getenv("STRIPE_API_VERSION", "2023-10-16"),
        )

    @property
    def azul(self) -> Optional[AzulConfig]:
        merchant_id = os.getenv("AZUL_MERCHANT_ID")
        auth_key = get_secret("AZUL_AUTH_KEY", default="")
        if not merchant_id or not auth_key:
            return None

        return AzulConfig(
            merchant_id=merchant_id,
            merchant_name=os.getenv("AZUL_MERCHANT_NAME", ""),
            merchant_type=os.getenv("AZUL_MERCHANT_TYPE", ""),
            currency_code=os.getenv("AZUL_CURRENCY_CODE", "214"),
            auth_key=auth_key,
            api_url=os.getenv(
                "AZUL_API_URL",
                "https://pagos.azul.com.do/webservices/JSON/Default.aspx",
            ),
            api_version=os.getenv("AZUL_API_VERSION", "1.0"),
        )

    _default_user_service_url = (
        f"{MONOLITH_INTERNAL_BASE_URL}/auth" if _IS_DEVELOPMENT else "http://user-service:5001"
    )
    _default_order_service_url = (
        f"{MONOLITH_INTERNAL_BASE_URL}/orders" if _IS_DEVELOPMENT else "http://order-service:5002"
    )
    _default_notification_service_url = (
        f"{MONOLITH_INTERNAL_BASE_URL}/notifications"
        if _IS_DEVELOPMENT
        else "http://notification-service:5003"
    )

    USER_SERVICE_URL: str = os.getenv("USER_SERVICE_URL", _default_user_service_url)
    ORDER_SERVICE_URL: str = os.getenv("ORDER_SERVICE_URL", _default_order_service_url)
    NOTIFICATION_SERVICE_URL: str = os.getenv(
        "NOTIFICATION_SERVICE_URL",
        _default_notification_service_url,
    )
    USER_VALIDATION_ENABLED: bool = os.getenv("USER_VALIDATION_ENABLED", "false").lower() == "true"
    USER_VALIDATE_PATH: str = os.getenv("USER_VALIDATE_PATH", "")
    ORDER_VALIDATE_PATH: str = os.getenv("ORDER_VALIDATE_PATH", "/api/v1/orders/{order_id}")
    ORDER_PAYMENT_UPDATE_PATH: str = os.getenv("ORDER_PAYMENT_UPDATE_PATH", "/api/v1/orders/{order_id}/pay")
    NOTIFICATION_WEBHOOK_PATH: str = os.getenv("NOTIFICATION_WEBHOOK_PATH", "/api/v1/webhooks/payments")
    NOTIFICATION_WEBHOOK_API_KEY: str = get_secret("NOTIFICATION_WEBHOOK_API_KEY", default="")
    ALLOW_EXTERNAL_MOCKS: bool = os.getenv(
        "ALLOW_EXTERNAL_MOCKS",
        "true" if _IS_DEVELOPMENT else "false",
    ).lower() == "true"

    HTTP_TIMEOUT: int = int(os.getenv("HTTP_TIMEOUT", "30"))
    HTTP_CONNECT_TIMEOUT: float = float(os.getenv("HTTP_CONNECT_TIMEOUT", str(HTTP_TIMEOUT)))
    HTTP_READ_TIMEOUT: float = float(os.getenv("HTTP_READ_TIMEOUT", str(HTTP_TIMEOUT)))
    HTTP_POOL_CONNECTIONS: int = int(os.getenv("HTTP_POOL_CONNECTIONS", "20"))
    HTTP_POOL_MAXSIZE: int = int(os.getenv("HTTP_POOL_MAXSIZE", "50"))
    HTTP_RETRY_ATTEMPTS: int = int(os.getenv("HTTP_RETRY_ATTEMPTS", "3"))
    HTTP_RETRY_BASE_DELAY_SECONDS: float = float(os.getenv("HTTP_RETRY_BASE_DELAY_SECONDS", "0.2"))
    HTTP_RETRY_MAX_DELAY_SECONDS: float = float(os.getenv("HTTP_RETRY_MAX_DELAY_SECONDS", "2.0"))

    LOG_LEVEL: str = os.getenv("LOG_LEVEL", "INFO")
    LOG_FORMAT: str = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"

    ENABLE_METRICS: bool = os.getenv("ENABLE_METRICS", "True").lower() == "true"
    METRICS_PORT: int = int(os.getenv("METRICS_PORT", "9090"))


settings = Settings()
