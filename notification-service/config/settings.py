import os
from typing import Dict, List
from dataclasses import dataclass, field
from pathlib import Path


@dataclass
class Settings:
    """Application settings loaded from environment variables"""
    
    # Flask
    FLASK_ENV: str = os.getenv('FLASK_ENV', 'development')
    SECRET_KEY: str = os.getenv('SECRET_KEY', 'dev-secret-key-change-me')
    DEBUG: bool = FLASK_ENV == 'development'

    _SERVICE_ROOT: Path = Path(__file__).resolve().parent.parent
    _SQLITE_DEV_URL: str = f"sqlite:///{(_SERVICE_ROOT / 'notifications_dev.db').as_posix()}"
    _POSTGRES_DEFAULT_URL: str = "postgresql+psycopg://notif_user:notif_pass@localhost:5432/notifications"
    
    # Database
    DB_URL: str = os.getenv(
        'DB_URL',
        _POSTGRES_DEFAULT_URL if FLASK_ENV == 'production' else _SQLITE_DEV_URL
    )
    
    # Redis
    REDIS_URL: str = os.getenv('REDIS_URL', 'redis://localhost:6379/0')
    DEDUPE_TTL: int = int(os.getenv('DEDUPE_TTL', '86400'))  # 24 hours
    
    # RabbitMQ
    RABBITMQ_URL: str = os.getenv('RABBITMQ_URL', 'amqp://guest:guest@localhost:5672/')
    
    # JWT
    JWT_SECRET_KEY: str = os.getenv('JWT_SECRET_KEY', '')
    JWT_PUBLIC_KEY: str = os.getenv('JWT_PUBLIC_KEY', '')
    JWT_ALGORITHM: str = os.getenv('JWT_ALGORITHM', 'RS256')
    API_KEY: str = os.getenv('API_KEY', '')
    
    # Email Providers
    EMAIL_PROVIDER: str = os.getenv('EMAIL_PROVIDER', 'PREFERRED:smtp')
    SMTP_HOST: str = os.getenv('SMTP_HOST', 'localhost')
    SMTP_PORT: int = int(os.getenv('SMTP_PORT', '587'))
    SMTP_USER: str = os.getenv('SMTP_USER', '')
    SMTP_PASS: str = os.getenv('SMTP_PASS', '')
    SMTP_FROM: str = os.getenv('SMTP_FROM', 'noreply@example.com')
    SENDGRID_API_KEY: str = os.getenv('SENDGRID_API_KEY', '')
    SENDGRID_FROM: str = os.getenv('SENDGRID_FROM', 'noreply@example.com')
    
    # SMS Providers
    SMS_PROVIDER: str = os.getenv('SMS_PROVIDER', 'PREFERRED:twilio')
    TWILIO_ACCOUNT_SID: str = os.getenv('TWILIO_ACCOUNT_SID', '')
    TWILIO_AUTH_TOKEN: str = os.getenv('TWILIO_AUTH_TOKEN', '')
    TWILIO_PHONE: str = os.getenv('TWILIO_PHONE', '')
    AWS_REGION: str = os.getenv('AWS_REGION', 'us-east-1')
    AWS_ACCESS_KEY_ID: str = os.getenv('AWS_ACCESS_KEY_ID', '')
    AWS_SECRET_ACCESS_KEY: str = os.getenv('AWS_SECRET_ACCESS_KEY', '')
    
    # Webhooks
    ALLOWED_WEBHOOK_KEYS: str = os.getenv('ALLOWED_WEBHOOK_KEYS', '')
    
    # Rate Limiting
    RATE_LIMIT_EMAIL: int = int(os.getenv('RATE_LIMIT_EMAIL', '60'))  # per minute
    RATE_LIMIT_SMS: int = int(os.getenv('RATE_LIMIT_SMS', '20'))  # per minute
    
    # Retry Configuration
    MAX_RETRY_ATTEMPTS: int = int(os.getenv('MAX_RETRY_ATTEMPTS', '5'))
    RETRY_DELAYS: List[int] = field(
        default_factory=lambda: [60, 300, 900, 3600, 7200]
    )  # 1m, 5m, 15m, 1h, 2h
    
    # Observability
    PROMETHEUS_MULTIPROC_DIR: str = os.getenv('PROMETHEUS_MULTIPROC_DIR', '/tmp')
    OTEL_EXPORTER_OTLP_ENDPOINT: str = os.getenv('OTEL_EXPORTER_OTLP_ENDPOINT', '')
    
    # CORS
    CORS_ORIGINS: List[str] = field(
        default_factory=lambda: os.getenv(
            'CORS_ORIGINS',
            'http://localhost:3000,http://localhost:5173'
        ).split(',')
    )
    
    def parse_webhook_keys(self) -> Dict[str, str]:
        """Parse ALLOWED_WEBHOOK_KEYS into dict"""
        if not self.ALLOWED_WEBHOOK_KEYS:
            return {}
        
        keys = {}
        for pair in self.ALLOWED_WEBHOOK_KEYS.split(','):
            if ':' in pair:
                service, key = pair.split(':', 1)
                keys[service.strip()] = key.strip()
        return keys
    
    def parse_provider_config(self, provider_str: str) -> Dict[str, str]:
        """Parse provider configuration string"""
        config = {'PREFERRED': '', 'FALLBACK': ''}
        
        for part in provider_str.split(';'):
            if ':' in part:
                level, provider = part.split(':', 1)
                config[level.strip()] = provider.strip()
        
        return config
    
    @property
    def email_provider_config(self) -> Dict[str, str]:
        return self.parse_provider_config(self.EMAIL_PROVIDER)
    
    @property
    def sms_provider_config(self) -> Dict[str, str]:
        return self.parse_provider_config(self.SMS_PROVIDER)


settings = Settings()
