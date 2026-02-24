"""
Shipping Provider - Interfaz base (Strategy Pattern)
"""
from abc import ABC, abstractmethod
from typing import Dict, Any


class ShippingResult:
    """Resultado de crear un envío"""
    def __init__(self, success: bool, tracking_number: str, carrier: str, message: str = ""):
        self.success = success
        self.tracking_number = tracking_number
        self.carrier = carrier
        self.message = message


class ShippingProvider(ABC):
    """Interfaz para proveedores de envío"""
    
    @abstractmethod
    def create_shipment(
        self,
        order_id: str,
        shipping_address: Dict[str, Any],
        items: list,
        metadata: Dict[str, Any]
    ) -> ShippingResult:
        """Crea un envío"""
        pass
    
    @abstractmethod
    def cancel_shipment(self, tracking_number: str) -> bool:
        """Cancela un envío"""
        pass
    
    @abstractmethod
    def get_tracking_info(self, tracking_number: str) -> Dict[str, Any]:
        """Obtiene información de tracking"""
        pass
