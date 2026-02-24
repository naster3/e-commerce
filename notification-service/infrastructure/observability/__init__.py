"""Observability infrastructure module"""

from .logging import (
    StructuredLogger,
    JSONFormatter,
    setup_logging,
    get_logger,
    LogContext
)
from .metrics import (
    notifications_total,
    notifications_sent,
    notifications_failed,
    notifications_retried,
    notifications_dlq,
    provider_requests,
    provider_latency,
    rate_limit_hits,
    queue_size,
    dedupe_hits,
    track_notification_sent,
    track_notification_failed,
    track_notification_created,
    track_notification_retry,
    track_notification_dlq,
    track_rate_limit_hit,
    track_dedupe_hit,
    track_provider_request,
    measure_time,
    MetricsContext
)
from .tracing import (
    TracingManager,
    tracing,
    trace_function,
    trace_async_function
)

__all__ = [
    # Logging
    'StructuredLogger',
    'JSONFormatter',
    'setup_logging',
    'get_logger',
    'LogContext',
    # Metrics
    'notifications_total',
    'notifications_sent',
    'notifications_failed',
    'notifications_retried',
    'notifications_dlq',
    'provider_requests',
    'provider_latency',
    'rate_limit_hits',
    'queue_size',
    'dedupe_hits',
    'track_notification_sent',
    'track_notification_failed',
    'track_notification_created',
    'track_notification_retry',
    'track_notification_dlq',
    'track_rate_limit_hit',
    'track_dedupe_hit',
    'track_provider_request',
    'measure_time',
    'MetricsContext',
    # Tracing
    'TracingManager',
    'tracing',
    'trace_function',
    'trace_async_function',
]