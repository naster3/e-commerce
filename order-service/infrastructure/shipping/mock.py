"""
Mock Shipping Provider - Para desarrollo y testing
"""
from typing import Dict, Any
import uuid
import random

from .base import ShippingProvider, ShippingResult


class MockShippingProvider(ShippingProvider):
    """Proveedor de envío mock que simula operaciones"""
    
    CARRIERS = ["DHL", "FedEx", "UPS", "USPS"]
    
    def create_shipment(
        self,
        order_id: str,
        shipping_address: Dict[str, Any],
        items: list,
        metadata: Dict[str, Any]
    ) -> ShippingResult:
        """Simula la creación de un envío"""
        tracking_number = f"TRK{uuid.uuid4().hex[:12].upper()}"
        carrier = random.choice(self.CARRIERS)
        
        return ShippingResult(
            success=True,
            tracking_number=tracking_number,
            carrier=carrier,
            message=f"Envío creado con {carrier}"
        )
    
    def cancel_shipment(self, tracking_number: str) -> bool:
        """Simula cancelación de envío"""
        return True
    
    def get_tracking_info(self, tracking_number: str) -> Dict[str, Any]:
        """Simula obtener info de tracking"""
        return {
            'trackingNumber': tracking_number,
            'status': 'IN_TRANSIT',
            'estimatedDelivery': '2025-10-30T00:00:00Z',
            'events': [
                {
                    'timestamp': '2025-10-26T10:00:00Z',
                    'status': 'PICKED_UP',
                    'location': 'Origin facility'
                }
            ]
        }
