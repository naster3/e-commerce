"""
Interfaz base para gateways de pago.
Implementa el patrón Strategy para permitir múltiples pasarelas.
"""
from abc import ABC, abstractmethod
from typing import Dict, Any, Optional
from dataclasses import dataclass


@dataclass
class PaymentResult:
    """Resultado de una operación de pago"""
    success: bool
    payment_id: Optional[str] = None
    transaction_id: Optional[str] = None
    status: str = "PENDING"
    error_code: Optional[str] = None
    error_message: Optional[str] = None
    raw_response: Optional[Dict[str, Any]] = None
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "success": self.success,
            "payment_id": self.payment_id,
            "transaction_id": self.transaction_id,
            "status": self.status,
            "error_code": self.error_code,
            "error_message": self.error_message,
            "raw_response": self.raw_response
        }


class PaymentGateway(ABC):
    """
    Interfaz abstracta para gateways de pago.
    Todas las pasarelas deben implementar estos métodos.
    """
    
    def __init__(self, config: Dict[str, Any]):
        """
        Inicializa el gateway con su configuración.
        
        Args:
            config: Diccionario con las credenciales y configuración
        """
        self.config = config
        self.name = self.__class__.__name__
    
    @abstractmethod
    def create_payment(
        self,
        amount: float,
        currency: str,
        payment_method_token: Optional[str] = None,
        customer_email: Optional[str] = None,
        description: Optional[str] = None,
        metadata: Optional[Dict[str, Any]] = None
    ) -> PaymentResult:
        """
        Crea un intento de pago.
        
        Args:
            amount: Monto del pago
            currency: Código de moneda (USD, DOP, etc.)
            payment_method_token: Token del método de pago
            customer_email: Email del cliente
            description: Descripción del pago
            metadata: Metadatos adicionales
            
        Returns:
            PaymentResult con el resultado de la operación
        """
        pass
    
    @abstractmethod
    def confirm_payment(
        self,
        payment_id: str,
        payment_method_token: Optional[str] = None
    ) -> PaymentResult:
        """
        Confirma un pago previamente creado.
        
        Args:
            payment_id: ID del pago en la pasarela
            payment_method_token: Token del método de pago (si es necesario)
            
        Returns:
            PaymentResult con el resultado de la confirmación
        """
        pass
    
    @abstractmethod
    def cancel_payment(
        self,
        payment_id: str,
        reason: Optional[str] = None
    ) -> PaymentResult:
        """
        Cancela un pago.
        
        Args:
            payment_id: ID del pago en la pasarela
            reason: Razón de la cancelación
            
        Returns:
            PaymentResult con el resultado de la cancelación
        """
        pass
    
    @abstractmethod
    def refund_payment(
        self,
        payment_id: str,
        amount: Optional[float] = None,
        reason: Optional[str] = None
    ) -> PaymentResult:
        """
        Reembolsa un pago (total o parcial).
        
        Args:
            payment_id: ID del pago en la pasarela
            amount: Monto a reembolsar (None = reembolso total)
            reason: Razón del reembolso
            
        Returns:
            PaymentResult con el resultado del reembolso
        """
        pass
    
    @abstractmethod
    def get_payment_status(self, payment_id: str) -> PaymentResult:
        """
        Obtiene el estado actual de un pago.
        
        Args:
            payment_id: ID del pago en la pasarela
            
        Returns:
            PaymentResult con el estado actual
        """
        pass
    
    @abstractmethod
    def verify_webhook_signature(
        self,
        payload: bytes,
        signature: str
    ) -> bool:
        """
        Verifica la firma de un webhook.
        
        Args:
            payload: Payload del webhook
            signature: Firma a verificar
            
        Returns:
            True si la firma es válida
        """
        pass
    
    def validate_amount(self, amount: float, currency: str) -> bool:
        """
        Valida que el monto sea válido para la pasarela.
        
        Args:
            amount: Monto a validar
            currency: Moneda
            
        Returns:
            True si el monto es válido
        """
        if amount <= 0:
            return False
        
        # Validar límites según la pasarela
        # Esto puede ser sobreescrito por cada implementación
        return True
