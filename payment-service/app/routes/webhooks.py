"""
Rutas para webhooks, health checks y métricas.
"""
import hashlib
import logging
from datetime import datetime, UTC
from typing import Any, Optional
from flask import Blueprint, request, jsonify
from sqlalchemy import text
from sqlalchemy.exc import IntegrityError
from ..config import settings
from ..adapters import GatewayFactory
from ..utils.database import get_db
from ..models import IdempotencyKey


logger = logging.getLogger(__name__)

# Blueprints
webhook_bp = Blueprint("webhooks", __name__, url_prefix="/webhooks")
health_bp = Blueprint("health", __name__)


def _hash_payload(payload: bytes) -> str:
    return hashlib.sha256(payload).hexdigest()


def _normalize_event_id(value: Any) -> Optional[str]:
    if value is None:
        return None
    text_value = str(value).strip()
    return text_value or None


def _extract_stripe_event_id(event_data: dict[str, Any]) -> Optional[str]:
    direct = _normalize_event_id(event_data.get("id"))
    if direct:
        return direct
    event_type = _normalize_event_id(event_data.get("type")) or "unknown"
    payment_intent_id = _normalize_event_id(event_data.get("data", {}).get("object", {}).get("id"))
    if payment_intent_id:
        return f"{event_type}:{payment_intent_id}"
    return None


def _extract_azul_event_id(event_data: dict[str, Any]) -> Optional[str]:
    direct = (
        _normalize_event_id(event_data.get("event_id"))
        or _normalize_event_id(event_data.get("EventId"))
        or _normalize_event_id(event_data.get("TransactionId"))
        or _normalize_event_id(event_data.get("RRN"))
    )
    if direct:
        return direct

    event_type = _normalize_event_id(event_data.get("EventType")) or "azul"
    payment_id = (
        _normalize_event_id(event_data.get("AzulOrderId"))
        or _normalize_event_id(event_data.get("azul_order_id"))
        or _normalize_event_id(event_data.get("payment_id"))
    )
    if payment_id:
        return f"{event_type}:{payment_id}"
    return None


def _is_duplicate_webhook_event(
    *,
    provider: str,
    event_id: str,
    request_path: str,
    payload_hash: str,
) -> tuple[bool, Optional[tuple[dict[str, str], int]]]:
    db = get_db()
    dedupe_key = f"webhook:{provider}:{event_id}"
    existing = (
        db.query(IdempotencyKey)
        .filter(IdempotencyKey.idempotency_key == dedupe_key)
        .filter(IdempotencyKey.method == "POST")
        .filter(IdempotencyKey.path == request_path)
        .first()
    )
    if existing is None:
        return False, None

    existing_hash_raw = getattr(existing, "request_hash", "")
    existing_hash = existing_hash_raw if isinstance(existing_hash_raw, str) else str(existing_hash_raw)
    if existing_hash != payload_hash:
        return False, (
            {
                "error": "EVENT_ID_CONFLICT",
                "message": "El event_id ya fue usado con un payload diferente",
            },
            409,
        )
    return True, None


def _store_webhook_event_dedupe(
    *,
    provider: str,
    event_id: str,
    request_path: str,
    payload_hash: str,
) -> None:
    db = get_db()
    dedupe_key = f"webhook:{provider}:{event_id}"
    record = IdempotencyKey(
        idempotency_key=dedupe_key,
        method="POST",
        path=request_path,
        request_hash=payload_hash,
        response_status=200,
        response_body={"status": "success", "provider": provider},
    )
    db.add(record)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
    except Exception:
        db.rollback()
        raise


@webhook_bp.route("/stripe", methods=["POST"])
def stripe_webhook():
    """
    POST /webhooks/stripe
    
    Recibe webhooks de Stripe.
    Verifica la firma y procesa el evento.
    """
    try:
        payload = request.data
        payload_hash = _hash_payload(payload)
        signature = request.headers.get("Stripe-Signature")
        
        if not signature:
            return jsonify({"error": "Missing signature"}), 400
        
        # Obtener gateway de Stripe
        gateway = GatewayFactory.get_gateway("STRIPE")
        if not gateway:
            logger.error("Stripe gateway no configurado")
            return jsonify({"error": "Gateway not configured"}), 500
        
        # Verificar firma
        if not gateway.verify_webhook_signature(payload, signature):
            logger.warning("Firma de webhook de Stripe inválida")
            return jsonify({"error": "Invalid signature"}), 400
        
        # Procesar evento
        event_data = request.get_json(silent=True) or {}
        event_id = _extract_stripe_event_id(event_data)
        if event_id:
            is_duplicate, conflict = _is_duplicate_webhook_event(
                provider="stripe",
                event_id=event_id,
                request_path=request.path,
                payload_hash=payload_hash,
            )
            if conflict:
                conflict_payload, conflict_status = conflict
                return jsonify(conflict_payload), conflict_status
            if is_duplicate:
                logger.info("Webhook Stripe duplicado ignorado: %s", event_id)
                return jsonify({"status": "duplicate", "event_id": event_id}), 200

        event_type = event_data.get("type")
        
        logger.info(f"Webhook de Stripe recibido: {event_type}")
        
        # Procesar según el tipo de evento
        if event_type == "payment_intent.succeeded":
            _handle_stripe_payment_succeeded(event_data)
        elif event_type == "payment_intent.payment_failed":
            _handle_stripe_payment_failed(event_data)
        elif event_type == "charge.refunded":
            _handle_stripe_charge_refunded(event_data)

        if event_id:
            _store_webhook_event_dedupe(
                provider="stripe",
                event_id=event_id,
                request_path=request.path,
                payload_hash=payload_hash,
            )
        
        return jsonify({"status": "success"}), 200
    
    except Exception as e:
        logger.error("Error procesando webhook de Stripe: %s", str(e))
        return jsonify({"error": "Internal error"}), 500


@webhook_bp.route("/azul", methods=["POST"])
def azul_webhook():
    """
    POST /webhooks/azul
    
    Recibe webhooks de Azul.
    Verifica la firma y procesa el evento.
    """
    try:
        payload = request.data
        payload_hash = _hash_payload(payload)
        signature = request.headers.get("X-Azul-Signature")
        
        if not signature:
            return jsonify({"error": "Missing signature"}), 400
        
        # Obtener gateway de Azul
        gateway = GatewayFactory.get_gateway("AZUL")
        if not gateway:
            logger.error("Azul gateway no configurado")
            return jsonify({"error": "Gateway not configured"}), 500
        
        # Verificar firma
        if not gateway.verify_webhook_signature(payload, signature):
            logger.warning("Firma de webhook de Azul inválida")
            return jsonify({"error": "Invalid signature"}), 400
        
        # Procesar evento
        event_data = request.get_json(silent=True) or {}
        event_id = _extract_azul_event_id(event_data)
        if event_id:
            is_duplicate, conflict = _is_duplicate_webhook_event(
                provider="azul",
                event_id=event_id,
                request_path=request.path,
                payload_hash=payload_hash,
            )
            if conflict:
                conflict_payload, conflict_status = conflict
                return jsonify(conflict_payload), conflict_status
            if is_duplicate:
                logger.info("Webhook Azul duplicado ignorado: %s", event_id)
                return jsonify({"status": "duplicate", "event_id": event_id}), 200

        logger.info(f"Webhook de Azul recibido: {event_data.get('EventType')}")
        
        # Procesar según el tipo de evento
        _handle_azul_webhook(event_data)

        if event_id:
            _store_webhook_event_dedupe(
                provider="azul",
                event_id=event_id,
                request_path=request.path,
                payload_hash=payload_hash,
            )
        
        return jsonify({"status": "success"}), 200
    
    except Exception as e:
        logger.error("Error procesando webhook de Azul: %s", str(e))
        return jsonify({"error": "Internal error"}), 500


@health_bp.route("/health", methods=["GET"])
def health_check():
    """
    GET /health
    
    Health check endpoint para Kubernetes/Docker.
    
    Returns:
        200: Servicio saludable
        503: Servicio no disponible
    """
    try:
        # Verificar base de datos
        db = get_db()
        db.execute(text("SELECT 1"))
        
        # Verificar gateways configurados
        available_gateways = GatewayFactory.get_available_gateways()
        
        return jsonify({
            "status": "healthy",
            "version": settings.APP_VERSION,
            "timestamp": datetime.now(UTC).isoformat(),
            "services": {
                "database": "up",
                "gateways": available_gateways
            }
        }), 200
    
    except Exception as e:
        logger.error("Health check falló: %s", str(e))
        return jsonify({
            "status": "unhealthy",
            "error": "dependency_check_failed",
            "timestamp": datetime.now(UTC).isoformat()
        }), 503


@health_bp.route("/ready", methods=["GET"])
def readiness_check():
    """
    GET /ready
    
    Readiness check para Kubernetes.
    Verifica que el servicio esté listo para recibir tráfico.
    """
    try:
        # Verificar dependencias críticas
        db = get_db()
        db.execute(text("SELECT 1"))
        
        available_gateways = GatewayFactory.get_available_gateways()
        
        if not available_gateways:
            return jsonify({
                "status": "not_ready",
                "reason": "No payment gateways configured"
            }), 503
        
        return jsonify({
            "status": "ready",
            "timestamp": datetime.now(UTC).isoformat()
        }), 200
    
    except Exception as e:
        logger.error("Readiness check falló: %s", str(e))
        return jsonify({
            "status": "not_ready",
            "error": "dependency_check_failed"
        }), 503


@health_bp.route("/metrics", methods=["GET"])
def metrics():
    """
    GET /metrics
    
    Endpoint de métricas básicas (compatible con Prometheus).
    """
    try:
        db = get_db()
        
        # Obtener estadísticas básicas
        from ..models import Payment, PaymentStatus
        
        total_payments = db.query(Payment).count()
        approved_payments = db.query(Payment)\
            .filter(Payment.status == PaymentStatus.APPROVED)\
            .count()
        pending_payments = db.query(Payment)\
            .filter(Payment.status == PaymentStatus.PENDING)\
            .count()
        declined_payments = db.query(Payment)\
            .filter(Payment.status == PaymentStatus.DECLINED)\
            .count()
        
        # Formato Prometheus
        metrics_text = f"""# HELP payment_total Total number of payments
# TYPE payment_total counter
payment_total {total_payments}

# HELP payment_approved_total Total approved payments
# TYPE payment_approved_total counter
payment_approved_total {approved_payments}

# HELP payment_pending_total Total pending payments
# TYPE payment_pending_total gauge
payment_pending_total {pending_payments}

# HELP payment_declined_total Total declined payments
# TYPE payment_declined_total counter
payment_declined_total {declined_payments}
"""
        
        return metrics_text, 200, {"Content-Type": "text/plain"}
    
    except Exception as e:
        logger.error(f"Error obteniendo métricas: {str(e)}")
        return "# Error obtaining metrics\n", 500, {"Content-Type": "text/plain"}


# Handlers privados para webhooks

def _handle_stripe_payment_succeeded(event_data: dict) -> None:
    """Maneja evento de pago exitoso de Stripe."""
    try:
        payment_intent = event_data.get("data", {}).get("object", {})
        gateway_payment_id = payment_intent.get("id")
        
        if not gateway_payment_id:
            return
        
        db = get_db()
        from ..models import Payment, PaymentStatus
        
        payment = db.query(Payment)\
            .filter(Payment.gateway_payment_id == gateway_payment_id)\
            .first()
        
        if payment is not None:
            setattr(payment, "status", PaymentStatus.APPROVED)
            setattr(payment, "processed_at", datetime.now(UTC))
            db.commit()
            logger.info(f"Pago {payment.id} actualizado a APPROVED desde webhook")
    
    except Exception as e:
        logger.error(f"Error manejando payment_intent.succeeded: {str(e)}")


def _handle_stripe_payment_failed(event_data: dict) -> None:
    """Maneja evento de pago fallido de Stripe."""
    try:
        payment_intent = event_data.get("data", {}).get("object", {})
        gateway_payment_id = payment_intent.get("id")
        
        if not gateway_payment_id:
            return
        
        db = get_db()
        from ..models import Payment, PaymentStatus
        
        payment = db.query(Payment)\
            .filter(Payment.gateway_payment_id == gateway_payment_id)\
            .first()
        
        if payment is not None:
            setattr(payment, "status", PaymentStatus.DECLINED)
            last_error = payment_intent.get("last_payment_error", {})
            setattr(payment, "error_code", last_error.get("code"))
            setattr(payment, "error_message", last_error.get("message"))
            db.commit()
            logger.info(f"Pago {payment.id} actualizado a DECLINED desde webhook")
    
    except Exception as e:
        logger.error(f"Error manejando payment_intent.payment_failed: {str(e)}")


def _handle_stripe_charge_refunded(event_data: dict) -> None:
    """Maneja evento de reembolso de Stripe."""
    try:
        charge = event_data.get("data", {}).get("object", {})
        payment_intent_id = charge.get("payment_intent")
        
        if not payment_intent_id:
            return
        
        db = get_db()
        from ..models import Payment, PaymentStatus
        
        payment = db.query(Payment)\
            .filter(Payment.gateway_payment_id == payment_intent_id)\
            .first()
        
        if payment is not None:
            setattr(payment, "status", PaymentStatus.REFUNDED)
            setattr(payment, "refunded_at", datetime.now(UTC))
            db.commit()
            logger.info(f"Pago {payment.id} actualizado a REFUNDED desde webhook")
    
    except Exception as e:
        logger.error(f"Error manejando charge.refunded: {str(e)}")


def _handle_azul_webhook(event_data: dict) -> None:
    """Maneja webhooks de Azul."""
    try:
        if not event_data:
            return

        gateway_payment_id = (
            event_data.get("AzulOrderId")
            or event_data.get("azul_order_id")
            or event_data.get("payment_id")
            or event_data.get("data", {}).get("AzulOrderId")
        )
        if not gateway_payment_id:
            return

        event_type = (event_data.get("EventType") or event_data.get("event_type") or "").lower()
        iso_code = str(event_data.get("IsoCode") or event_data.get("iso_code") or "").strip()

        db = get_db()
        from ..models import Payment, PaymentStatus

        payment = db.query(Payment).filter(Payment.gateway_payment_id == gateway_payment_id).first()
        if payment is None:
            logger.warning("Webhook Azul sin pago local: %s", gateway_payment_id)
            return

        next_status = None
        if "refund" in event_type:
            next_status = PaymentStatus.REFUNDED
            setattr(payment, "refunded_at", datetime.now(UTC))
        elif "void" in event_type or "cancel" in event_type:
            next_status = PaymentStatus.CANCELLED
        elif iso_code == "00" or "approved" in event_type:
            next_status = PaymentStatus.APPROVED
            setattr(payment, "processed_at", datetime.now(UTC))
        elif iso_code:
            next_status = PaymentStatus.DECLINED

        if next_status is not None:
            setattr(payment, "status", next_status)
            current_error_code = getattr(payment, "error_code", None)
            setattr(
                payment,
                "error_code",
                None if next_status == PaymentStatus.APPROVED else (iso_code or current_error_code),
            )
            setattr(
                payment,
                "error_message",
                None if next_status == PaymentStatus.APPROVED else event_data.get("ResponseMessage"),
            )
            db.commit()
            logger.info("Pago %s actualizado a %s desde webhook Azul", payment.id, next_status.value)

    except Exception as e:
        logger.error("Error manejando webhook de Azul: %s", str(e))
