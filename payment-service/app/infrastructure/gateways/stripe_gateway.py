"""
Implementación del gateway de pago para Stripe.
Maneja toda la comunicación con la API de Stripe.
"""
import stripe
import logging
from typing import Dict, Any, Optional, Literal
from stripe import CardError, SignatureVerificationError, StripeError
from ...config import settings
from .base_gateway import PaymentGateway, PaymentResult


logger = logging.getLogger(__name__)
StripeCancellationReason = Literal[
    "abandoned",
    "duplicate",
    "fraudulent",
    "requested_by_customer",
]


class StripeGateway(PaymentGateway):
    """
    Adaptador para procesar pagos con Stripe.
    """
    
    def __init__(self, config: Dict[str, Any]):
        """
        Inicializa el gateway de Stripe.
        
        Args:
            config: Debe incluir 'secret_key', 'webhook_secret', etc.
        """
        super().__init__(config)
        stripe.api_key = config.get("secret_key")
        stripe.api_version = config.get("api_version", "2023-10-16")
        stripe.max_network_retries = max(0, int(settings.HTTP_RETRY_ATTEMPTS) - 1)
        self.webhook_secret = config.get("webhook_secret")
        
        logger.info("Stripe Gateway inicializado")
    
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
        Crea un PaymentIntent en Stripe.
        """
        try:
            # Convertir monto a centavos (Stripe trabaja en centavos)
            amount_cents = int(amount * 100)
            
            params = {
                "amount": amount_cents,
                "currency": currency.lower(),
                "description": description,
                "metadata": metadata or {}
            }
            
            # Agregar método de pago si se proporciona
            if payment_method_token:
                params["payment_method"] = payment_method_token
                params["confirm"] = True
                params["automatic_payment_methods"] = {"enabled": False}
            else:
                params["automatic_payment_methods"] = {"enabled": True}
            
            # Crear PaymentIntent
            payment_intent = stripe.PaymentIntent.create(**params)
            
            # Determinar estado
            status = self._map_stripe_status(payment_intent.status)
            
            return PaymentResult(
                success=True,
                payment_id=payment_intent.id,
                transaction_id=payment_intent.id,
                status=status,
                raw_response={
                    "client_secret": payment_intent.client_secret,
                    "status": payment_intent.status,
                    "amount": payment_intent.amount,
                    "currency": payment_intent.currency
                }
            )
        
        except CardError as e:
            logger.error(f"Error de tarjeta en Stripe: {str(e)}")
            return PaymentResult(
                success=False,
                status="DECLINED",
                error_code=e.code,
                error_message=str(e.user_message),
                raw_response={"error": e.json_body}
            )
        
        except StripeError as e:
            logger.error(f"Error de Stripe: {str(e)}")
            return PaymentResult(
                success=False,
                status="ERROR",
                error_code=e.code if hasattr(e, 'code') else "STRIPE_ERROR",
                error_message=str(e),
                raw_response={"error": str(e)}
            )
        
        except Exception as e:
            logger.error(f"Error inesperado en create_payment: {str(e)}")
            return PaymentResult(
                success=False,
                status="ERROR",
                error_code="UNEXPECTED_ERROR",
                error_message=str(e)
            )
    
    def confirm_payment(
        self,
        payment_id: str,
        payment_method_token: Optional[str] = None
    ) -> PaymentResult:
        """
        Confirma un PaymentIntent en Stripe.
        """
        try:
            params = {}
            if payment_method_token:
                params["payment_method"] = payment_method_token
            
            payment_intent = stripe.PaymentIntent.confirm(payment_id, **params)
            
            status = self._map_stripe_status(payment_intent.status)
            success = payment_intent.status in ["succeeded", "processing"]
            
            return PaymentResult(
                success=success,
                payment_id=payment_intent.id,
                transaction_id=payment_intent.id,
                status=status,
                raw_response={
                    "status": payment_intent.status,
                    "amount": payment_intent.amount,
                    "currency": payment_intent.currency
                }
            )
        
        except StripeError as e:
            logger.error(f"Error al confirmar pago en Stripe: {str(e)}")
            return PaymentResult(
                success=False,
                status="ERROR",
                error_code=e.code if hasattr(e, 'code') else "STRIPE_ERROR",
                error_message=str(e)
            )
    
    def cancel_payment(
        self,
        payment_id: str,
        reason: Optional[str] = None
    ) -> PaymentResult:
        """
        Cancela un PaymentIntent en Stripe.
        """
        try:
            cancellation_reason = self._to_stripe_cancellation_reason(reason)
            if cancellation_reason is not None:
                payment_intent = stripe.PaymentIntent.cancel(
                    payment_id,
                    cancellation_reason=cancellation_reason,
                )
            else:
                payment_intent = stripe.PaymentIntent.cancel(payment_id)
            
            return PaymentResult(
                success=True,
                payment_id=payment_intent.id,
                status="CANCELLED",
                raw_response={"status": payment_intent.status}
            )
        
        except StripeError as e:
            logger.error(f"Error al cancelar pago en Stripe: {str(e)}")
            return PaymentResult(
                success=False,
                status="ERROR",
                error_code=e.code if hasattr(e, 'code') else "STRIPE_ERROR",
                error_message=str(e)
            )
    
    def refund_payment(
        self,
        payment_id: str,
        amount: Optional[float] = None,
        reason: Optional[str] = None
    ) -> PaymentResult:
        """
        Crea un reembolso en Stripe.
        """
        try:
            params: Dict[str, Any] = {"payment_intent": payment_id}
            
            if amount:
                params["amount"] = int(amount * 100)  # Convertir a centavos
            
            if reason:
                params["reason"] = reason
            
            refund = stripe.Refund.create(**params)
            refund_payment_intent = refund.payment_intent
            if isinstance(refund_payment_intent, str):
                refund_payment_id: Optional[str] = refund_payment_intent
            elif refund_payment_intent is None:
                refund_payment_id = None
            else:
                expanded_payment_id = getattr(refund_payment_intent, "id", None)
                refund_payment_id = expanded_payment_id if isinstance(expanded_payment_id, str) else None
            
            return PaymentResult(
                success=True,
                payment_id=refund_payment_id,
                transaction_id=refund.id,
                status="REFUNDED",
                raw_response={
                    "refund_id": refund.id,
                    "status": refund.status,
                    "amount": refund.amount,
                    "currency": refund.currency
                }
            )
        
        except StripeError as e:
            logger.error(f"Error al reembolsar en Stripe: {str(e)}")
            return PaymentResult(
                success=False,
                status="ERROR",
                error_code=e.code if hasattr(e, 'code') else "STRIPE_ERROR",
                error_message=str(e)
            )
    
    def get_payment_status(self, payment_id: str) -> PaymentResult:
        """
        Obtiene el estado de un PaymentIntent en Stripe.
        """
        try:
            payment_intent = stripe.PaymentIntent.retrieve(payment_id)
            
            status = self._map_stripe_status(payment_intent.status)
            
            return PaymentResult(
                success=True,
                payment_id=payment_intent.id,
                transaction_id=payment_intent.id,
                status=status,
                raw_response={
                    "status": payment_intent.status,
                    "amount": payment_intent.amount,
                    "currency": payment_intent.currency
                }
            )
        
        except StripeError as e:
            logger.error(f"Error al obtener estado en Stripe: {str(e)}")
            return PaymentResult(
                success=False,
                status="ERROR",
                error_code=e.code if hasattr(e, 'code') else "STRIPE_ERROR",
                error_message=str(e)
            )
    
    def verify_webhook_signature(
        self,
        payload: bytes,
        signature: str
    ) -> bool:
        """
        Verifica la firma de un webhook de Stripe.
        """
        try:
            stripe.Webhook.construct_event(
                payload,
                signature,
                self.webhook_secret
            )
            return True
        except ValueError:
            logger.error("Payload de webhook inválido")
            return False
        except SignatureVerificationError:
            logger.error("Firma de webhook inválida")
            return False
    
    def _to_stripe_cancellation_reason(
        self, reason: Optional[str]
    ) -> Optional[StripeCancellationReason]:
        """Normalize external reason to Stripe literal reasons."""
        if reason is None:
            return None

        normalized = reason.strip().lower()
        if normalized == "abandoned":
            return "abandoned"
        if normalized == "duplicate":
            return "duplicate"
        if normalized == "fraudulent":
            return "fraudulent"
        if normalized == "requested_by_customer":
            return "requested_by_customer"
        return None

    def _map_stripe_status(self, stripe_status: str) -> str:
        """
        Mapea el estado de Stripe a nuestros estados internos.
        """
        status_map = {
            "requires_payment_method": "PENDING",
            "requires_confirmation": "PENDING",
            "requires_action": "PENDING",
            "processing": "PENDING",
            "requires_capture": "APPROVED",
            "succeeded": "APPROVED",
            "canceled": "CANCELLED",
            "failed": "DECLINED"
        }
        
        return status_map.get(stripe_status, "ERROR")
