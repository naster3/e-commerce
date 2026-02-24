import logging
from typing import Optional, Dict, Any
from functools import wraps

try:
    from opentelemetry import trace
    from opentelemetry.sdk.trace import TracerProvider
    from opentelemetry.sdk.trace.export import BatchSpanProcessor
    from opentelemetry.exporter.otlp.proto.http.trace_exporter import OTLPSpanExporter
    from opentelemetry.sdk.resources import Resource
    from opentelemetry.trace import Status, StatusCode
    OTEL_AVAILABLE = True
except ImportError:
    OTEL_AVAILABLE = False

from config.settings import settings


logger = logging.getLogger(__name__)


class TracingManager:
    """
    Manager for distributed tracing using OpenTelemetry.
    Sends traces to Jaeger or other OTLP-compatible backends.
    """
    
    def __init__(self):
        self.tracer = None
        self.enabled = False
        
        if OTEL_AVAILABLE and settings.OTEL_EXPORTER_OTLP_ENDPOINT:
            self._setup_tracing()
    
    def _setup_tracing(self):
        """Setup OpenTelemetry tracing"""
        try:
            # Create resource
            resource = Resource.create({
                "service.name": "notification-service",
                "service.version": "1.0.0",
                "deployment.environment": settings.FLASK_ENV
            })
            
            # Create tracer provider
            provider = TracerProvider(resource=resource)
            
            # Create OTLP exporter
            otlp_exporter = OTLPSpanExporter(
                endpoint=f"{settings.OTEL_EXPORTER_OTLP_ENDPOINT}/v1/traces"
            )
            
            # Add span processor
            provider.add_span_processor(BatchSpanProcessor(otlp_exporter))
            
            # Set global tracer provider
            trace.set_tracer_provider(provider)
            
            # Get tracer
            self.tracer = trace.get_tracer(__name__)
            self.enabled = True
            
            logger.info("Distributed tracing enabled")
            
        except Exception as e:
            logger.error(f"Failed to setup tracing: {e}")
            self.enabled = False
    
    def start_span(
        self,
        name: str,
        attributes: Optional[Dict[str, Any]] = None
    ):
        """
        Start a new span.
        
        Usage:
            with tracing.start_span('send_email', {'user_id': '123'}):
                send_email()
        """
        if not self.enabled or not self.tracer:
            return DummySpan()

        normalized_attributes = (
            {key: str(value) for key, value in attributes.items()}
            if attributes
            else None
        )
        return self.tracer.start_as_current_span(
            name,
            attributes=normalized_attributes,
        )
    
    def add_event(self, span, name: str, attributes: Optional[Dict[str, Any]] = None):
        """Add an event to a span"""
        if not self.enabled:
            return
        
        if attributes:
            span.add_event(name, attributes)
        else:
            span.add_event(name)
    
    def set_status(self, span, status: str, description: str = ""):
        """Set span status"""
        if not self.enabled:
            return
        
        if status == 'ok':
            span.set_status(Status(StatusCode.OK))
        elif status == 'error':
            span.set_status(Status(StatusCode.ERROR, description))
    
    def record_exception(self, span, exception: Exception):
        """Record an exception in a span"""
        if not self.enabled:
            return
        
        span.record_exception(exception)
        span.set_status(Status(StatusCode.ERROR, str(exception)))


class DummySpan:
    """Dummy span for when tracing is disabled"""
    
    def __enter__(self):
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        pass
    
    def set_attribute(self, key, value):
        pass
    
    def add_event(self, name, attributes=None):
        pass
    
    def set_status(self, status):
        pass
    
    def record_exception(self, exception):
        pass


# Global tracing manager
tracing = TracingManager()


def trace_function(name: Optional[str] = None, attributes: Optional[Dict[str, Any]] = None):
    """
    Decorator to trace a function.
    
    Usage:
        @trace_function('send_notification', {'channel': 'email'})
        def send_notification():
            ...
    """
    def decorator(func):
        span_name = name or f"{func.__module__}.{func.__name__}"
        
        @wraps(func)
        def wrapper(*args, **kwargs):
            with tracing.start_span(span_name, attributes) as span:
                try:
                    result = func(*args, **kwargs)
                    tracing.set_status(span, 'ok')
                    return result
                except Exception as e:
                    tracing.record_exception(span, e)
                    raise
        
        return wrapper
    return decorator


def trace_async_function(name: Optional[str] = None, attributes: Optional[Dict[str, Any]] = None):
    """
    Decorator to trace an async function.
    
    Usage:
        @trace_async_function('async_send_notification')
        async def send_notification():
            ...
    """
    def decorator(func):
        span_name = name or f"{func.__module__}.{func.__name__}"
        
        @wraps(func)
        async def wrapper(*args, **kwargs):
            with tracing.start_span(span_name, attributes) as span:
                try:
                    result = await func(*args, **kwargs)
                    tracing.set_status(span, 'ok')
                    return result
                except Exception as e:
                    tracing.record_exception(span, e)
                    raise
        
        return wrapper
    return decorator
