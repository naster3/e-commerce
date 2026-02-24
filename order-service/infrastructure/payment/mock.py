"""
Mock Payment Provider - Para desarrollo y testing
"""
from typing import Dict, Any
from decimal import Decimal
import uuid
import random

from .base import PaymentProvider, PaymentResult


class MockPaymentProvider(PaymentProvider):
    """Proveedor de pago mock que simula transacciones"""
    
    def __init__(self, success_rate: float = 0.95):
        """
        Args:
            success_rate: Porcentaje de éxito (0.0 a 1.0)
        """
        self.success_rate = success_rate
    
    def charge(
        self,
        amount: Decimal,
        currency: str,
        payment_method: str,
        metadata: Dict[str, Any]
    ) -> PaymentResult:
        """Simula un cargo"""
        # Genera ID de transacción
        transaction_id = f"txn_mock_{uuid.uuid4().hex[:16]}"
        
        # Simula éxito/fallo basado en success_rate
        success = random.random() < self.success_rate
        
        if success:
            return PaymentResult(
                success=True,
                transaction_id=transaction_id,
                message=f"Pago exitoso de {amount} {currency}"
            )
        else:
            return PaymentResult(
                success=False,
                transaction_id=transaction_id,
                message="Pago rechazado: fondos insuficientes (simulado)"
            )
    
    def refund(
        self,
        transaction_id: str,
        amount: Decimal,
        reason: str = ""
    ) -> PaymentResult:
        """Simula un reembolso"""
        return PaymentResult(
            success=True,
            transaction_id=f"refund_{transaction_id}",
            message=f"Reembolso procesado: {reason or 'Sin razón especificada'}"
        )
