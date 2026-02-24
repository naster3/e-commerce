"""Infrastructure layer - External integrations and implementations.

This module intentionally keeps optional integrations (MQ/observability/providers)
as best-effort imports so core application imports keep working even when a local
environment is missing non-critical dependencies.
"""

# Core infrastructure (required)
from .db import (
    db,
    Database,
    SQLAlchemyNotificationRepository,
    SQLAlchemyTemplateRepository,
    SQLAlchemyPreferenceRepository,
)
from .cache import redis_client, RedisClient
from .auth import jwt_auth, require_auth, optional_auth, require_role

__all__ = [
    "db",
    "Database",
    "SQLAlchemyNotificationRepository",
    "SQLAlchemyTemplateRepository",
    "SQLAlchemyPreferenceRepository",
    "redis_client",
    "RedisClient",
    "jwt_auth",
    "require_auth",
    "optional_auth",
    "require_role",
]

# Optional provider imports
try:
    from .email import SMTPProvider, SendGridProvider
    __all__.extend(["SMTPProvider", "SendGridProvider"])
except Exception:
    pass

try:
    from .sms import TwilioProvider, AWSSNSProvider
    __all__.extend(["TwilioProvider", "AWSSNSProvider"])
except Exception:
    pass

# Optional message queue imports
try:
    from .mq import RabbitMQConsumer, RabbitMQPublisher, create_consumer, get_publisher
    __all__.extend(["RabbitMQConsumer", "RabbitMQPublisher", "create_consumer", "get_publisher"])
except Exception:
    pass

# Optional observability imports
try:
    from .observability import (
        setup_logging,
        get_logger,
        track_notification_sent,
        track_notification_failed,
        tracing,
        trace_function,
    )
    __all__.extend(
        [
            "setup_logging",
            "get_logger",
            "track_notification_sent",
            "track_notification_failed",
            "tracing",
            "trace_function",
        ]
    )
except Exception:
    pass
