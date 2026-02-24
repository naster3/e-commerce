from prometheus_client import Counter, Histogram, Gauge, Info
import time
from functools import wraps
from typing import Callable, Optional


# Notification metrics
notifications_total = Counter(
    'notifications_total',
    'Total number of notifications created',
    ['event_name', 'channel']
)

notifications_sent = Counter(
    'notifications_sent_total',
    'Total number of notifications sent successfully',
    ['event_name', 'channel', 'provider']
)

notifications_failed = Counter(
    'notifications_failed_total',
    'Total number of failed notifications',
    ['event_name', 'channel', 'provider', 'error_type']
)

notifications_retried = Counter(
    'notifications_retried_total',
    'Total number of notification retries',
    ['event_name', 'channel']
)

notifications_dlq = Counter(
    'notifications_dlq_total',
    'Total number of notifications sent to DLQ',
    ['event_name', 'channel']
)

# Provider metrics
provider_requests = Counter(
    'provider_requests_total',
    'Total requests to notification providers',
    ['provider', 'channel', 'status']
)

provider_latency = Histogram(
    'provider_latency_seconds',
    'Provider request latency in seconds',
    ['provider', 'channel'],
    buckets=[0.1, 0.5, 1.0, 2.0, 5.0, 10.0]
)

# Rate limiting metrics
rate_limit_hits = Counter(
    'rate_limit_hits_total',
    'Total number of rate limit hits',
    ['channel', 'user_id']
)

# Queue metrics
queue_size = Gauge(
    'notification_queue_size',
    'Current size of notification queue',
    ['queue_name']
)

# Deduplication metrics
dedupe_hits = Counter(
    'dedupe_hits_total',
    'Total number of duplicate events detected',
    ['event_name']
)

# Service info
service_info = Info('notification_service', 'Notification Service Information')
service_info.info({
    'version': '1.0.0',
    'service': 'notification-service'
})


def track_notification_sent(event_name: str, channel: str, provider: str):
    """Track a successful notification send"""
    notifications_sent.labels(
        event_name=event_name,
        channel=channel,
        provider=provider
    ).inc()


def track_notification_failed(
    event_name: str,
    channel: str,
    provider: str,
    error_type: str
):
    """Track a failed notification"""
    notifications_failed.labels(
        event_name=event_name,
        channel=channel,
        provider=provider,
        error_type=error_type
    ).inc()


def track_notification_created(event_name: str, channel: str):
    """Track notification creation"""
    notifications_total.labels(
        event_name=event_name,
        channel=channel
    ).inc()


def track_notification_retry(event_name: str, channel: str):
    """Track notification retry"""
    notifications_retried.labels(
        event_name=event_name,
        channel=channel
    ).inc()


def track_notification_dlq(event_name: str, channel: str):
    """Track notification sent to DLQ"""
    notifications_dlq.labels(
        event_name=event_name,
        channel=channel
    ).inc()


def track_rate_limit_hit(channel: str, user_id: str):
    """Track rate limit hit"""
    rate_limit_hits.labels(
        channel=channel,
        user_id=user_id or 'anonymous'
    ).inc()


def track_dedupe_hit(event_name: str):
    """Track duplicate event detection"""
    dedupe_hits.labels(event_name=event_name).inc()


def track_provider_request(provider: str, channel: str, status: str, duration: float):
    """Track provider request"""
    provider_requests.labels(
        provider=provider,
        channel=channel,
        status=status
    ).inc()
    
    provider_latency.labels(
        provider=provider,
        channel=channel
    ).observe(duration)


def measure_time(metric: Histogram, **labels):
    """
    Decorator to measure execution time of a function.
    
    Usage:
        @measure_time(provider_latency, provider='smtp', channel='email')
        def send_email():
            ...
    """
    def decorator(func: Callable) -> Callable:
        @wraps(func)
        def wrapper(*args, **kwargs):
            start_time = time.time()
            try:
                result = func(*args, **kwargs)
                return result
            finally:
                duration = time.time() - start_time
                metric.labels(**labels).observe(duration)
        
        return wrapper
    return decorator


class MetricsContext:
    """
    Context manager for tracking metrics within a code block.
    
    Usage:
        with MetricsContext(provider_latency, provider='smtp', channel='email'):
            send_email()
    """
    
    def __init__(self, metric: Histogram, **labels):
        self.metric = metric
        self.labels = labels
        self.start_time: Optional[float] = None
    
    def __enter__(self):
        self.start_time = time.time()
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        if self.start_time is None:
            return
        duration = time.time() - self.start_time
        self.metric.labels(**self.labels).observe(duration)
