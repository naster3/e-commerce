"""
Configuración de logging estructurado.
"""
import logging
import sys
from datetime import datetime, UTC
from typing import Any, Dict
import json
from ..config import settings


class StructuredLogger(logging.Logger):
    """
    Logger que genera logs en formato JSON estructurado.
    Útil para sistemas de observabilidad como ELK, Datadog, etc.
    """
    
    def _log_structured(
        self,
        level: int,
        msg: str,
        extra: Dict[str, Any] | None = None,
        **kwargs
    ):
        """
        Genera un log en formato JSON estructurado.
        """
        log_data = {
            "timestamp": datetime.now(UTC).isoformat(),
            "level": logging.getLevelName(level),
            "message": msg,
            "service": settings.APP_NAME,
            "version": settings.APP_VERSION,
            "environment": settings.ENVIRONMENT
        }
        
        if extra:
            log_data.update(extra)
        
        # Agregar cualquier otro campo del kwargs
        for key, value in kwargs.items():
            if key not in log_data:
                log_data[key] = value
        
        super()._log(level, json.dumps(log_data), ())


def setup_logging():
    """
    Configura el sistema de logging de la aplicación.
    """
    # Determinar nivel de log
    log_level = getattr(logging, settings.LOG_LEVEL.upper(), logging.INFO)
    
    # Configurar formato
    if settings.ENVIRONMENT == "production":
        # En producción, usar formato JSON
        formatter = logging.Formatter(
            '{"timestamp":"%(asctime)s","level":"%(levelname)s",'
            '"logger":"%(name)s","message":"%(message)s",'
            '"service":"' + settings.APP_NAME + '"}'
        )
    else:
        # En desarrollo, usar formato legible
        formatter = logging.Formatter(
            settings.LOG_FORMAT,
            datefmt='%Y-%m-%d %H:%M:%S'
        )
    
    # Configurar handler para stdout
    handler = logging.StreamHandler(sys.stdout)
    handler.setFormatter(formatter)
    handler.setLevel(log_level)
    
    # Configurar logger raíz
    root_logger = logging.getLogger()
    root_logger.setLevel(log_level)
    root_logger.addHandler(handler)
    
    # Silenciar logs muy verbosos de librerías externas
    logging.getLogger("urllib3").setLevel(logging.WARNING)
    logging.getLogger("requests").setLevel(logging.WARNING)
    logging.getLogger("stripe").setLevel(logging.INFO)
    
    # Log de inicialización
    logger = logging.getLogger(__name__)
    logger.info(
        f"Logging configurado - Nivel: {settings.LOG_LEVEL}, "
        f"Ambiente: {settings.ENVIRONMENT}"
    )


def get_logger(name: str) -> logging.Logger:
    """
    Obtiene un logger configurado.
    
    Args:
        name: Nombre del logger (usualmente __name__)
        
    Returns:
        Logger configurado
    """
    return logging.getLogger(name)


class LogContext:
    """
    Context manager para agregar contexto a los logs.
    
    Uso:
        with LogContext(trace_id="123", user_id="456"):
            logger.info("Processing payment")
    """
    
    def __init__(self, **kwargs):
        self.context = kwargs
        self.old_factory = None
    
    def __enter__(self):
        old_factory = logging.getLogRecordFactory()
        
        def record_factory(*args, **kwargs):
            record = old_factory(*args, **kwargs)
            for key, value in self.context.items():
                setattr(record, key, value)
            return record
        
        self.old_factory = old_factory
        logging.setLogRecordFactory(record_factory)
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        if self.old_factory:
            logging.setLogRecordFactory(self.old_factory)


def log_payment_event(
    logger: logging.Logger,
    event_type: str,
    payment_id: str,
    trace_id: str,
    **kwargs
):
    """
    Helper para loggear eventos de pago con formato consistente.
    
    Args:
        logger: Logger a usar
        event_type: Tipo de evento (CREATED, APPROVED, etc.)
        payment_id: ID del pago
        trace_id: ID de traza
        **kwargs: Campos adicionales
    """
    log_data = {
        "event_type": event_type,
        "payment_id": payment_id,
        "trace_id": trace_id,
        **kwargs
    }
    
    logger.info(
        f"Payment event: {event_type}",
        extra=log_data
    )
