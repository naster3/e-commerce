import logging
import json
import sys
from datetime import datetime, UTC
from typing import Any, Callable, Dict, Optional


class StructuredLogger(logging.Logger):
    """
    Structured logger that outputs JSON-formatted logs.
    Useful for centralized logging systems like ELK, Splunk, etc.
    """
    
    def _log_structured(
        self,
        level: int,
        msg: str,
        extra: Optional[Dict[str, Any]] = None,
        **kwargs
    ) -> None:
        """Log a structured message"""
        record = {
            'timestamp': datetime.now(UTC).isoformat().replace('+00:00', 'Z'),
            'level': logging.getLevelName(level),
            'message': msg,
            'service': 'notification-service',
        }
        
        if extra:
            record.update(extra)
        
        # Add exception info if present
        if 'exc_info' in kwargs and kwargs['exc_info']:
            import traceback
            record['exception'] = traceback.format_exc()
        
        self._log(level, json.dumps(record), (), **kwargs)


class JSONFormatter(logging.Formatter):
    """
    JSON formatter for structured logging.
    """
    
    def format(self, record: logging.LogRecord) -> str:
        log_data = {
            'timestamp': datetime.now(UTC).isoformat().replace('+00:00', 'Z'),
            'level': record.levelname,
            'logger': record.name,
            'message': record.getMessage(),
            'service': 'notification-service',
        }
        
        # Add extra fields
        user_id = getattr(record, "user_id", None)
        if user_id is not None:
            log_data["user_id"] = user_id

        notification_id = getattr(record, "notification_id", None)
        if notification_id is not None:
            log_data["notification_id"] = notification_id

        event_name = getattr(record, "event_name", None)
        if event_name is not None:
            log_data["event_name"] = event_name
        
        # Add exception info
        if record.exc_info:
            log_data['exception'] = self.formatException(record.exc_info)
        
        # Add stack trace if present
        if record.stack_info:
            log_data['stack_trace'] = record.stack_info
        
        return json.dumps(log_data)


def setup_logging(level: str = 'INFO', structured: bool = True):
    """
    Setup application logging.
    
    Args:
        level: Logging level (DEBUG, INFO, WARNING, ERROR, CRITICAL)
        structured: Whether to use JSON structured logging
    """
    log_level = getattr(logging, level.upper(), logging.INFO)
    
    # Create handler
    handler = logging.StreamHandler(sys.stdout)
    
    if structured:
        formatter = JSONFormatter()
    else:
        formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )
    
    handler.setFormatter(formatter)
    
    # Configure root logger
    root_logger = logging.getLogger()
    root_logger.setLevel(log_level)
    root_logger.addHandler(handler)
    
    # Reduce noise from third-party libraries
    logging.getLogger('pika').setLevel(logging.WARNING)
    logging.getLogger('urllib3').setLevel(logging.WARNING)
    logging.getLogger('werkzeug').setLevel(logging.WARNING)


def get_logger(name: str) -> logging.Logger:
    """Get a logger instance"""
    return logging.getLogger(name)


class LogContext:
    """
    Context manager for adding contextual information to logs.
    
    Usage:
        with LogContext(user_id='123', notification_id='456'):
            logger.info('Processing notification')
    """
    
    def __init__(self, **kwargs):
        self.context = kwargs
        self.old_factory: Optional[Callable[..., logging.LogRecord]] = None
    
    def __enter__(self):
        old_factory = logging.getLogRecordFactory()
        self.old_factory = old_factory
        
        def record_factory(*args, **kwargs):
            record = old_factory(*args, **kwargs)
            for key, value in self.context.items():
                setattr(record, key, value)
            return record
        
        logging.setLogRecordFactory(record_factory)
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        if self.old_factory is not None:
            logging.setLogRecordFactory(self.old_factory)
