# MIT License - Shopping Cart Service
"""
Message Bus simple para domain events.
"""
import logging
from typing import Callable, Dict, List, Type

from ..domain.events import DomainEvent

logger = logging.getLogger(__name__)


class MessageBus:
    """Message Bus simple para publicar y suscribirse a domain events"""
    
    def __init__(self):
        self.handlers: Dict[Type[DomainEvent], List[Callable]] = {}
    
    def subscribe(self, event_type: Type[DomainEvent], handler: Callable):
        """Suscribe un handler a un tipo de evento"""
        if event_type not in self.handlers:
            self.handlers[event_type] = []
        self.handlers[event_type].append(handler)
        logger.debug(f"Handler suscrito a {event_type.__name__}")
    
    def publish(self, event: DomainEvent):
        """Publica un evento a todos los handlers suscritos"""
        event_type = type(event)
        handlers = self.handlers.get(event_type, [])
        
        logger.info(f"Publicando evento: {event_type.__name__}")
        
        for handler in handlers:
            try:
                handler(event)
            except Exception as e:
                logger.error(f"Error al manejar evento {event_type.__name__}: {e}")
    
    def clear(self):
        """Limpia todos los handlers (útil para testing)"""
        self.handlers.clear()


# Instancia global del message bus
message_bus = MessageBus()


# Event handlers por defecto
def log_cart_updated(event):
    """Handler que loguea cuando se actualiza un carrito"""
    from ..domain.events import CartUpdated
    if isinstance(event, CartUpdated):
        logger.info(f"Carrito {event.cart_id} actualizado - Acción: {event.action}")


def invalidate_cart_cache(event):
    """Handler que invalida el cache cuando se actualiza un carrito"""
    from ..domain.events import CartUpdated
    from .cache import cache_client
    
    if isinstance(event, CartUpdated):
        cache_key = f"cart:{event.cart_id}"
        cache_client.delete(cache_key)
        logger.debug(f"Cache invalidado para carrito {event.cart_id}")


# Suscribir handlers por defecto
from ..domain.events import CartUpdated
message_bus.subscribe(CartUpdated, log_cart_updated)
message_bus.subscribe(CartUpdated, invalidate_cart_cache)
