"""
Servicio de pagos - LÃ³gica de negocio.
Orquesta las operaciones de pago entre gateways y base de datos.
"""
import logging
import uuid
from datetime import datetime, UTC
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
from typing import Optional, Dict, Any, List
from sqlalchemy.orm import Session
from ..models import Payment, PaymentEvent, PaymentStatus, PaymentGateway as PaymentGatewayEnum
from ..adapters import GatewayFactory
from ..schemas import PaymentCreateRequest
from .external_services import ExternalServices


logger = logging.getLogger(__name__)
SENSITIVE_EVENT_KEYS = {
    "payment_method_token",
    "cardnumber",
    "expiration",
    "cvc",
    "client_secret",
    "authhash",
    "authorization",
}


class PaymentService:
    """
    Servicio principal para gestionar pagos.
    """
    
    def __init__(self, db: Session):
        """
        Inicializa el servicio de pagos.
        
        Args:
            db: SesiÃ³n de base de datos SQLAlchemy
        """
        self.db = db
        self.external_services = ExternalServices()
    
    def create_payment(
        self,
        request: PaymentCreateRequest,
        trace_id: Optional[str] = None
    ) -> Payment:
        """
        Crea un nuevo pago.
        
        Args:
            request: Datos del pago a crear
            trace_id: ID de traza para seguimiento
            
        Returns:
            Payment creado
            
        Raises:
            ValueError: Si hay errores de validaciÃ³n
            Exception: Si hay errores en el proceso
        """
        try:
            # Generar trace_id si no se proporciona
            if not trace_id:
                trace_id = f"PAY-{uuid.uuid4().hex[:16].upper()}"
            
            safe_request = self._sanitize_for_event(self._model_to_dict(request))
            logger.info("[%s] Creando pago: %s", trace_id, safe_request)
            
            # Validar usuario con User Service
            if not self.external_services.validate_user(request.user_id, trace_id):
                raise ValueError(f"Usuario {request.user_id} no vÃ¡lido")
            
            # Validar orden con Order Service
            order_data = self.external_services.validate_order(
                request.order_id,
                trace_id
            )
            if not order_data:
                raise ValueError(f"Orden {request.order_id} no encontrada")
            
            # Verificar que el monto coincida con la orden
            order_amount = self._to_decimal(order_data.get("amount", 0))
            request_amount = self._to_decimal(request.amount)
            if abs(order_amount - request_amount) > Decimal("0.01"):
                raise ValueError(
                    f"El monto del pago ({float(request_amount)}) no coincide "
                    f"con el monto de la orden ({float(order_amount)})"
                )
            
            # Obtener gateway
            gateway = GatewayFactory.get_gateway(request.gateway.value)
            if not gateway:
                raise ValueError(f"Gateway {request.gateway.value} no disponible")
            
            # Crear registro de pago en BD (PENDING)
            payment = Payment(
                trace_id=trace_id,
                user_id=request.user_id,
                order_id=request.order_id,
                amount=request_amount,
                currency=request.currency,
                gateway=PaymentGatewayEnum[request.gateway.value],
                status=PaymentStatus.PENDING,
                customer_email=request.customer_email,
                customer_name=request.customer_name,
                description=request.description,
                extra_data=request.metadata or {}  # Campo renombrado para evitar conflicto con SQLAlchemy
            )
            
            self.db.add(payment)
            self.db.flush()
            
            # Crear evento inicial
            self._create_payment_event(
                payment.id,
                "PAYMENT_CREATED",
                PaymentStatus.PENDING,
                {"request": safe_request}
            )
            
            # Intentar crear el pago en la pasarela
            result = gateway.create_payment(
                amount=request.amount,
                currency=request.currency,
                payment_method_token=request.payment_method_token,
                customer_email=request.customer_email,
                description=request.description,
                metadata={
                    **(request.metadata or {}),
                    "trace_id": trace_id,
                    "order_id": request.order_id,
                    "user_id": request.user_id
                }
            )
            
            # Actualizar payment con respuesta del gateway
            payment.gateway_payment_id = result.payment_id
            payment.gateway_transaction_id = result.transaction_id
            
            if result.success:
                payment.status = self._status_from_gateway(result.status)
                if result.status == "APPROVED":
                    payment.processed_at = datetime.now(UTC)
                
                logger.info(f"[{trace_id}] Pago creado exitosamente: {result.payment_id}")
                
                # Crear evento de Ã©xito
                self._create_payment_event(
                    payment.id,
                    "PAYMENT_GATEWAY_SUCCESS",
                    payment.status,
                    {"gateway_response": self._sanitize_for_event(result.to_dict())}
                )
                
                # Si el pago fue aprobado, notificar
                if result.status == "APPROVED":
                    self._notify_payment_approved(payment, trace_id)
            
            else:
                payment.status = self._status_from_gateway(result.status)
                payment.error_code = result.error_code
                payment.error_message = result.error_message
                
                logger.warning(
                    f"[{trace_id}] Pago rechazado/error: "
                    f"{result.error_code} - {result.error_message}"
                )
                
                # Crear evento de error
                self._create_payment_event(
                    payment.id,
                    "PAYMENT_GATEWAY_ERROR",
                    payment.status,
                    {"error": self._sanitize_for_event(result.to_dict())}
                )
                
                # Notificar fallo
                self._notify_payment_failed(payment, trace_id)
            
            self.db.commit()
            return payment
        
        except Exception as e:
            self.db.rollback()
            logger.error("[%s] Error creando pago: %s", trace_id, str(e))
            raise
    
    def confirm_payment(
        self,
        payment_id: str,
        payment_method_token: Optional[str] = None
    ) -> Payment:
        """
        Confirma un pago existente.
        
        Args:
            payment_id: ID del pago
            payment_method_token: Token del mÃ©todo de pago
            
        Returns:
            Payment actualizado
        """
        payment = self._get_payment(payment_id)
        
        if payment.status != PaymentStatus.PENDING:
            raise ValueError(
                f"El pago debe estar en estado PENDING para confirmarse. "
                f"Estado actual: {payment.status}"
            )
        
        gateway = GatewayFactory.get_gateway(payment.gateway.value)
        if not gateway:
            raise ValueError(f"Gateway {payment.gateway.value} no disponible")
        
        result = gateway.confirm_payment(
            payment.gateway_payment_id,
            payment_method_token
        )
        
        payment.status = self._status_from_gateway(result.status)
        if result.success and result.status == "APPROVED":
            payment.processed_at = datetime.now(UTC)
            self._notify_payment_approved(payment, payment.trace_id)
        elif not result.success:
            payment.error_code = result.error_code
            payment.error_message = result.error_message
            self._notify_payment_failed(payment, payment.trace_id)
        
        self._create_payment_event(
            payment.id,
            "PAYMENT_CONFIRMED",
            payment.status,
            {"result": self._sanitize_for_event(result.to_dict())}
        )
        
        self.db.commit()
        return payment
    
    def cancel_payment(
        self,
        payment_id: str,
        reason: Optional[str] = None
    ) -> Payment:
        """
        Cancela un pago.
        
        Args:
            payment_id: ID del pago
            reason: RazÃ³n de la cancelaciÃ³n
            
        Returns:
            Payment actualizado
        """
        payment = self._get_payment(payment_id)
        
        if payment.status not in [PaymentStatus.PENDING, PaymentStatus.APPROVED]:
            raise ValueError(
                f"El pago no puede ser cancelado en estado {payment.status}"
            )
        
        gateway = GatewayFactory.get_gateway(payment.gateway.value)
        if not gateway:
            raise ValueError(f"Gateway {payment.gateway.value} no disponible")
        
        result = gateway.cancel_payment(payment.gateway_payment_id, reason)
        
        if result.success:
            payment.status = PaymentStatus.CANCELLED
            logger.info("[%s] Pago cancelado exitosamente", payment.trace_id)
        else:
            payment.error_code = result.error_code
            payment.error_message = result.error_message
            logger.error("[%s] Error cancelando pago: %s", payment.trace_id, result.error_message)
        
        self._create_payment_event(
            payment.id,
            "PAYMENT_CANCELLED",
            payment.status,
            {"reason": reason, "result": self._sanitize_for_event(result.to_dict())}
        )
        
        self.db.commit()
        return payment
    
    def refund_payment(
        self,
        payment_id: str,
        amount: Optional[float] = None,
        reason: Optional[str] = None
    ) -> Payment:
        """
        Reembolsa un pago (total o parcial).
        
        Args:
            payment_id: ID del pago
            amount: Monto a reembolsar (None = total)
            reason: RazÃ³n del reembolso
            
        Returns:
            Payment actualizado
        """
        payment = self._get_payment(payment_id)
        
        if payment.status != PaymentStatus.APPROVED:
            raise ValueError(
                f"Solo se pueden reembolsar pagos APPROVED. "
                f"Estado actual: {payment.status}"
            )
        
        # Validar monto de reembolso
        refund_amount = self._to_decimal(amount) if amount else self._to_decimal(payment.amount)
        available_for_refund = self._to_decimal(payment.amount) - self._to_decimal(payment.refunded_amount)
        
        if refund_amount > available_for_refund:
            raise ValueError(
                f"Monto de reembolso ({float(refund_amount)}) excede el disponible "
                f"({float(available_for_refund)})"
            )
        
        gateway = GatewayFactory.get_gateway(payment.gateway.value)
        if not gateway:
            raise ValueError(f"Gateway {payment.gateway.value} no disponible")
        
        result = gateway.refund_payment(
            payment.gateway_payment_id,
            float(refund_amount),
            reason
        )
        
        if result.success:
            payment.refunded_amount = self._to_decimal(payment.refunded_amount) + refund_amount
            payment.refund_reason = reason
            payment.refunded_at = datetime.now(UTC)
            
            # Si se reembolsÃ³ todo, cambiar estado
            if self._to_decimal(payment.refunded_amount) >= self._to_decimal(payment.amount):
                payment.status = PaymentStatus.REFUNDED
            
            logger.info("[%s] Reembolso exitoso: $%s de $%s", payment.trace_id, refund_amount, payment.amount)
            
            # Notificar reembolso
            self._notify_payment_refunded(payment, payment.trace_id)
        else:
            payment.error_code = result.error_code
            payment.error_message = result.error_message
            logger.error("[%s] Error en reembolso: %s", payment.trace_id, result.error_message)
        
        self._create_payment_event(
            payment.id,
            "PAYMENT_REFUNDED",
            payment.status,
            {
                "amount": refund_amount,
                "reason": reason,
                "result": self._sanitize_for_event(result.to_dict())
            }
        )
        
        self.db.commit()
        return payment
    
    def get_payment(self, payment_id: str) -> Payment:
        """
        Obtiene un pago por ID.
        
        Args:
            payment_id: ID del pago
            
        Returns:
            Payment encontrado
        """
        return self._get_payment(payment_id)
    
    def get_payments_by_user(
        self,
        user_id: str,
        limit: int = 50,
        offset: int = 0
    ) -> List[Payment]:
        """
        Obtiene pagos de un usuario.
        
        Args:
            user_id: ID del usuario
            limit: LÃ­mite de resultados
            offset: Offset para paginaciÃ³n
            
        Returns:
            Lista de pagos
        """
        return self.db.query(Payment)\
            .filter(Payment.user_id == user_id)\
            .order_by(Payment.created_at.desc())\
            .limit(limit)\
            .offset(offset)\
            .all()
    
    def get_payments_by_order(self, order_id: str) -> List[Payment]:
        """
        Obtiene pagos de una orden.
        
        Args:
            order_id: ID de la orden
            
        Returns:
            Lista de pagos
        """
        return self.db.query(Payment)\
            .filter(Payment.order_id == order_id)\
            .order_by(Payment.created_at.desc())\
            .all()

    def _get_payment(self, payment_id: str) -> Payment:
        """Obtiene un pago o lanza excepción si no existe."""
        try:
            payment_uuid = uuid.UUID(str(payment_id))
        except (ValueError, TypeError, AttributeError):
            raise ValueError(f"Pago {payment_id} no encontrado")

        payment = self.db.query(Payment).filter(Payment.id == payment_uuid).first()
        if not payment:
            raise ValueError(f"Pago {payment_id} no encontrado")
        return payment
    
    def _create_payment_event(
        self,
        payment_id: uuid.UUID,
        event_type: str,
        status: PaymentStatus,
        data: Dict[str, Any]
    ) -> None:
        """Crea un evento de pago para auditorÃ­a."""
        event = PaymentEvent(
            payment_id=payment_id,
            event_type=event_type,
            status=status,
            data=self._sanitize_for_event(data),
        )
        self.db.add(event)
    
    def _notify_payment_approved(self, payment: Payment, trace_id: str) -> None:
        """Notifica que un pago fue aprobado."""
        try:
            self.external_services.update_order_payment_status(
                order_id=payment.order_id,
                payment_id=str(payment.id),
                payment_status="APPROVED",
                trace_id=trace_id,
            )
            self.external_services.send_payment_notification(
                payment_id=str(payment.id),
                user_id=payment.user_id,
                order_id=payment.order_id,
                status="APPROVED",
                amount=float(self._to_decimal(payment.amount)),
                currency=payment.currency,
                customer_email=payment.customer_email,
                trace_id=trace_id
            )
        except Exception as e:
            logger.error("[%s] Error enviando notificaciÃ³n: %s", trace_id, str(e))
    
    def _notify_payment_failed(self, payment: Payment, trace_id: str) -> None:
        """Notifica que un pago fallÃ³."""
        try:
            self.external_services.send_payment_notification(
                payment_id=str(payment.id),
                user_id=payment.user_id,
                order_id=payment.order_id,
                status=payment.status.value,
                amount=float(self._to_decimal(payment.amount)),
                currency=payment.currency,
                customer_email=payment.customer_email,
                error_message=payment.error_message,
                trace_id=trace_id
            )
        except Exception as e:
            logger.error("[%s] Error enviando notificaciÃ³n: %s", trace_id, str(e))
    
    def _notify_payment_refunded(self, payment: Payment, trace_id: str) -> None:
        """Notifica que un pago fue reembolsado."""
        try:
            self.external_services.send_payment_notification(
                payment_id=str(payment.id),
                user_id=payment.user_id,
                order_id=payment.order_id,
                status="REFUNDED",
                amount=float(self._to_decimal(payment.refunded_amount)),
                currency=payment.currency,
                customer_email=payment.customer_email,
                trace_id=trace_id
            )
        except Exception as e:
            logger.error("[%s] Error enviando notificaciÃ³n: %s", trace_id, str(e))

    @staticmethod
    def _status_from_gateway(status: str) -> PaymentStatus:
        try:
            return PaymentStatus[status]
        except KeyError:
            return PaymentStatus.ERROR

    @staticmethod
    def _to_decimal(value: Any) -> Decimal:
        if isinstance(value, Decimal):
            return value.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
        try:
            return Decimal(str(value)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
        except (InvalidOperation, TypeError, ValueError):
            return Decimal("0.00")

    @staticmethod
    def _model_to_dict(model: Any) -> Dict[str, Any]:
        if hasattr(model, "model_dump"):
            return model.model_dump()
        if hasattr(model, "dict"):
            return model.dict()
        return {}

    def _sanitize_for_event(self, value: Any) -> Any:
        if isinstance(value, dict):
            sanitized: Dict[str, Any] = {}
            for key, raw in value.items():
                if key.lower() in SENSITIVE_EVENT_KEYS:
                    sanitized[key] = "***"
                else:
                    sanitized[key] = self._sanitize_for_event(raw)
            return sanitized
        if isinstance(value, list):
            return [self._sanitize_for_event(item) for item in value]
        if isinstance(value, Decimal):
            return float(value)
        return value


