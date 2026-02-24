"""
Payment Provider - Interfaz base (Strategy Pattern)
"""
from abc import ABC, abstractmethod
from typing import Dict, Any
from decimal import Decimal


class PaymentResult:
    """Resultado de un intento de pago"""
    def __init__(self, success: bool, transaction_id: str, message: str = ""):
        self.success = success
        self.transaction_id = transaction_id
        self.message = message


class PaymentProvider(ABC):
    """Interfaz para proveedores de pago"""
    
    @abstractmethod
    def charge(
        self,
        amount: Decimal,
        currency: str,
        payment_method: str,
        metadata: Dict[str, Any]
    ) -> PaymentResult:
        """Procesa un cargo"""
        pass
    
    @abstractmethod
    def refund(
        self,
        transaction_id: str,
        amount: Decimal,
        reason: str = ""
    ) -> PaymentResult:
        """Procesa un reembolso"""
        pass
