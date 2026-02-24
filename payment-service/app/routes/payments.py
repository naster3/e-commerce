"""
Rutas API para operaciones de pago.
Define todos los endpoints REST del servicio.
"""
import hashlib
import json
import logging
from flask import Blueprint, request, jsonify
from sqlalchemy.orm import Session
from typing import Any, Optional

from pydantic import ValidationError

from ..config import settings
from ..models import IdempotencyKey
from ..schemas import (
    PaymentCancelRequest,
    PaymentConfirmRequest,
    PaymentCreateRequest,
    PaymentRefundRequest,
)
from ..services import PaymentService
from ..utils.auth import get_trace_id, require_auth
from ..utils.database import get_db
from ..utils.validators import validate_uuid
from shared.http import (
    parse_int_query_param as shared_parse_int_query_param,
    parse_json_body as shared_parse_json_body,
)


logger = logging.getLogger(__name__)

# Crear Blueprint
payment_bp = Blueprint("payments", __name__, url_prefix="/api/payments")


def _parse_json_body(
    *, required: bool
) -> tuple[dict[str, Any] | None, tuple[dict[str, Any], int] | None]:
    data, error = shared_parse_json_body(
        required=required,
        error_code="INVALID_JSON",
        invalid_json_message="El cuerpo debe ser un JSON valido",
        invalid_type_message="El cuerpo JSON debe ser un objeto",
        include_trace_id=True,
        trace_id_getter=get_trace_id,
    )
    return data, error


def _parse_int_query_param(
    name: str,
    *,
    default: int,
    min_value: int = 0,
    max_value: Optional[int] = None,
) -> tuple[Optional[int], Optional[str]]:
    value, error = shared_parse_int_query_param(
        name,
        default=default,
        min_value=min_value,
        max_value=max_value,
    )
    if error is None:
        return value, None

    # Keep legacy payment-service wording.
    return None, error.replace("Parametro", "El parametro")


def _get_idempotency_key() -> Optional[str]:
    value = request.headers.get("Idempotency-Key")
    if not value:
        return None
    value = value.strip()
    return value or None


def _request_hash(payload: dict) -> str:
    serialized = json.dumps(payload, sort_keys=True, separators=(",", ":"), default=str)
    return hashlib.sha256(serialized.encode("utf-8")).hexdigest()


def _find_idempotency_record(
    db: Session,
    *,
    idempotency_key: str,
    method: str,
    path: str,
) -> Optional[IdempotencyKey]:
    try:
        return (
            db.query(IdempotencyKey)
            .filter(IdempotencyKey.idempotency_key == idempotency_key)
            .filter(IdempotencyKey.method == method)
            .filter(IdempotencyKey.path == path)
            .first()
        )
    except Exception as exc:
        logger.warning("Idempotency lookup failed: %s", exc)
        return None


def _save_idempotency_record(
    db: Session,
    *,
    idempotency_key: str,
    method: str,
    path: str,
    request_hash: str,
    response_status: int,
    response_body: dict[str, Any],
) -> None:
    try:
        record = IdempotencyKey(
            idempotency_key=idempotency_key,
            method=method,
            path=path,
            request_hash=request_hash,
            response_status=response_status,
            response_body=response_body,
        )
        db.add(record)
        db.commit()
    except Exception as exc:
        db.rollback()
        logger.warning("Idempotency persistence failed: %s", exc)


def _enforce_idempotency(
    db: Session,
    *,
    payload: dict,
    trace_id: str,
) -> tuple[Optional[str], Optional[str], Optional[tuple[dict, int]]]:
    if not settings.ENFORCE_IDEMPOTENCY:
        return None, None, None

    idempotency_key = _get_idempotency_key()
    if not idempotency_key:
        return (
            None,
            None,
            (
                {
                    "error": "MISSING_IDEMPOTENCY_KEY",
                    "message": "Header Idempotency-Key es requerido",
                    "trace_id": trace_id,
                },
                400,
            ),
        )

    req_hash = _request_hash(payload)
    record = _find_idempotency_record(
        db,
        idempotency_key=idempotency_key,
        method=request.method,
        path=request.path,
    )
    if record is not None:
        stored_request_hash_raw = getattr(record, "request_hash", None)
        stored_request_hash = (
            stored_request_hash_raw
            if isinstance(stored_request_hash_raw, str)
            else (str(stored_request_hash_raw) if stored_request_hash_raw is not None else None)
        )
        if stored_request_hash != req_hash:
            return (
                idempotency_key,
                req_hash,
                (
                    {
                        "error": "IDEMPOTENCY_CONFLICT",
                        "message": "La clave de idempotencia ya fue usada para otra solicitud",
                        "trace_id": trace_id,
                    },
                    409,
                ),
            )
        response_body_raw = getattr(record, "response_body", None)
        response_body = response_body_raw if isinstance(response_body_raw, dict) else {}
        response_status_raw = getattr(record, "response_status", 500)
        response_status = int(response_status_raw) if isinstance(response_status_raw, (int, str)) else 500
        return (
            idempotency_key,
            req_hash,
            (
                {
                    **response_body,
                    "trace_id": trace_id,
                },
                response_status,
            ),
        )

    return idempotency_key, req_hash, None


def _maybe_store_idempotency(
    db: Session,
    *,
    idempotency_key: Optional[str],
    req_hash: Optional[str],
    payload: dict[str, Any],
    status_code: int,
) -> None:
    if not settings.ENFORCE_IDEMPOTENCY or not idempotency_key or not req_hash:
        return

    # Persistimos respuestas de éxito y errores de cliente (determinísticos).
    if 200 <= status_code < 500:
        _save_idempotency_record(
            db,
            idempotency_key=idempotency_key,
            method=request.method,
            path=request.path,
            request_hash=req_hash,
            response_status=status_code,
            response_body=payload,
        )


@payment_bp.route("/create", methods=["POST"])
@require_auth
def create_payment():
    """
    POST /api/payments/create
    
    Crea un nuevo pago.
    
    Request Body:
        PaymentCreateRequest
        
    Returns:
        201: PaymentResponse
        400: Error de validación
        500: Error del servidor
    """
    db: Session = get_db()
    trace_id = get_trace_id()
    raw_data: dict[str, Any] = {}

    try:
        parsed_data, json_error = _parse_json_body(required=True)
        if json_error:
            payload, status_code = json_error
            return jsonify(payload), status_code
        if parsed_data is None:
            return jsonify({"error": "INVALID_JSON", "message": "El cuerpo JSON es requerido"}), 400
        raw_data = parsed_data

        idempotency_key, req_hash, cached = _enforce_idempotency(
            db, payload=raw_data, trace_id=trace_id
        )
        if cached:
            payload, status_code = cached
            return jsonify(payload), status_code

        request_data = PaymentCreateRequest(**raw_data)
        # Crear pago
        service = PaymentService(db)
        payment = service.create_payment(request_data, trace_id)

        response_payload = payment.to_dict()
        _maybe_store_idempotency(
            db,
            idempotency_key=idempotency_key,
            req_hash=req_hash,
            payload=response_payload,
            status_code=201,
        )
        return jsonify(response_payload), 201

    except ValidationError as e:
        logger.warning("[%s] Error de validación: %s", trace_id, e.errors())
        payload = {
            "error": "VALIDATION_ERROR",
            "message": "Datos de entrada inválidos",
            "details": e.errors(),
            "trace_id": trace_id,
        }
        _maybe_store_idempotency(
            db,
            idempotency_key=_get_idempotency_key(),
            req_hash=_request_hash(raw_data) if raw_data else None,
            payload=payload,
            status_code=400,
        )
        return jsonify(payload), 400

    except ValueError as e:
        logger.warning("[%s] Error de negocio: %s", trace_id, str(e))
        payload = {
            "error": "BUSINESS_ERROR",
            "message": str(e),
            "trace_id": trace_id,
        }
        _maybe_store_idempotency(
            db,
            idempotency_key=_get_idempotency_key(),
            req_hash=_request_hash(raw_data) if raw_data else None,
            payload=payload,
            status_code=400,
        )
        return jsonify(payload), 400

    except Exception as e:
        logger.error("[%s] Error interno: %s", trace_id, str(e))
        return jsonify(
            {
                "error": "INTERNAL_ERROR",
                "message": "Error procesando el pago",
                "trace_id": trace_id,
            }
        ), 500


@payment_bp.route("/confirm", methods=["POST"])
@require_auth
def confirm_payment():
    """
    POST /api/payments/confirm
    
    Confirma un pago existente.
    
    Request Body:
        PaymentConfirmRequest
        
    Returns:
        200: PaymentResponse
        400: Error de validación
        404: Pago no encontrado
        500: Error del servidor
    """
    db: Session = get_db()
    trace_id = get_trace_id()
    raw_data: dict[str, Any] = {}

    try:
        parsed_data, json_error = _parse_json_body(required=True)
        if json_error:
            payload, status_code = json_error
            return jsonify(payload), status_code
        if parsed_data is None:
            return jsonify({"error": "INVALID_JSON", "message": "El cuerpo JSON es requerido"}), 400
        raw_data = parsed_data

        idempotency_key, req_hash, cached = _enforce_idempotency(
            db, payload=raw_data, trace_id=trace_id
        )
        if cached:
            payload, status_code = cached
            return jsonify(payload), status_code

        request_data = PaymentConfirmRequest(**raw_data)

        # Confirmar pago
        service = PaymentService(db)
        payment = service.confirm_payment(
            request_data.payment_id,
            request_data.payment_method_token
        )

        response_payload = payment.to_dict()
        _maybe_store_idempotency(
            db,
            idempotency_key=idempotency_key,
            req_hash=req_hash,
            payload=response_payload,
            status_code=200,
        )
        return jsonify(response_payload), 200

    except ValidationError as e:
        logger.warning("[%s] Error de validación: %s", trace_id, e.errors())
        payload = {
            "error": "VALIDATION_ERROR",
            "message": "Datos de entrada inválidos",
            "details": e.errors(),
            "trace_id": trace_id,
        }
        _maybe_store_idempotency(
            db,
            idempotency_key=_get_idempotency_key(),
            req_hash=_request_hash(raw_data) if raw_data else None,
            payload=payload,
            status_code=400,
        )
        return jsonify(payload), 400

    except ValueError as e:
        logger.warning("[%s] Error: %s", trace_id, str(e))
        is_not_found = "no encontrado" in str(e).lower()
        status_code = 404 if is_not_found else 400
        payload = {
            "error": "NOT_FOUND" if is_not_found else "BUSINESS_ERROR",
            "message": str(e),
            "trace_id": trace_id,
        }
        _maybe_store_idempotency(
            db,
            idempotency_key=_get_idempotency_key(),
            req_hash=_request_hash(raw_data) if raw_data else None,
            payload=payload,
            status_code=status_code,
        )
        return jsonify(payload), status_code

    except Exception as e:
        logger.error("[%s] Error interno: %s", trace_id, str(e))
        return jsonify(
            {
                "error": "INTERNAL_ERROR",
                "message": "Error confirmando el pago",
                "trace_id": trace_id,
            }
        ), 500


@payment_bp.route("/refund", methods=["POST"])
@require_auth
def refund_payment():
    """
    POST /api/payments/refund
    
    Reembolsa un pago (total o parcial).
    
    Request Body:
        PaymentRefundRequest
        
    Returns:
        200: PaymentResponse
        400: Error de validación o negocio
        404: Pago no encontrado
        500: Error del servidor
    """
    db: Session = get_db()
    trace_id = get_trace_id()
    raw_data: dict[str, Any] = {}

    try:
        parsed_data, json_error = _parse_json_body(required=True)
        if json_error:
            payload, status_code = json_error
            return jsonify(payload), status_code
        if parsed_data is None:
            return jsonify({"error": "INVALID_JSON", "message": "El cuerpo JSON es requerido"}), 400
        raw_data = parsed_data

        idempotency_key, req_hash, cached = _enforce_idempotency(
            db, payload=raw_data, trace_id=trace_id
        )
        if cached:
            payload, status_code = cached
            return jsonify(payload), status_code

        request_data = PaymentRefundRequest(**raw_data)

        # Reembolsar pago
        service = PaymentService(db)
        refund_amount = float(request_data.amount) if request_data.amount is not None else None
        payment = service.refund_payment(
            request_data.payment_id,
            refund_amount,
            request_data.reason
        )

        response_payload = payment.to_dict()
        _maybe_store_idempotency(
            db,
            idempotency_key=idempotency_key,
            req_hash=req_hash,
            payload=response_payload,
            status_code=200,
        )
        return jsonify(response_payload), 200

    except ValidationError as e:
        logger.warning("[%s] Error de validación: %s", trace_id, e.errors())
        payload = {
            "error": "VALIDATION_ERROR",
            "message": "Datos de entrada inválidos",
            "details": e.errors(),
            "trace_id": trace_id,
        }
        _maybe_store_idempotency(
            db,
            idempotency_key=_get_idempotency_key(),
            req_hash=_request_hash(raw_data) if raw_data else None,
            payload=payload,
            status_code=400,
        )
        return jsonify(payload), 400

    except ValueError as e:
        logger.warning("[%s] Error: %s", trace_id, str(e))
        is_not_found = "no encontrado" in str(e).lower()
        status_code = 404 if is_not_found else 400
        payload = {
            "error": "NOT_FOUND" if is_not_found else "BUSINESS_ERROR",
            "message": str(e),
            "trace_id": trace_id,
        }
        _maybe_store_idempotency(
            db,
            idempotency_key=_get_idempotency_key(),
            req_hash=_request_hash(raw_data) if raw_data else None,
            payload=payload,
            status_code=status_code,
        )
        return jsonify(payload), status_code

    except Exception as e:
        logger.error("[%s] Error interno: %s", trace_id, str(e))
        return jsonify(
            {
                "error": "INTERNAL_ERROR",
                "message": "Error procesando el reembolso",
                "trace_id": trace_id,
            }
        ), 500


@payment_bp.route("/cancel", methods=["POST"])
@require_auth
def cancel_payment():
    """
    POST /api/payments/cancel
    
    Cancela un pago.
    
    Request Body:
        PaymentCancelRequest
        
    Returns:
        200: PaymentResponse
        400: Error de validación
        404: Pago no encontrado
        500: Error del servidor
    """
    db: Session = get_db()
    trace_id = get_trace_id()
    raw_data: dict[str, Any] = {}

    try:
        parsed_data, json_error = _parse_json_body(required=True)
        if json_error:
            payload, status_code = json_error
            return jsonify(payload), status_code
        if parsed_data is None:
            return jsonify({"error": "INVALID_JSON", "message": "El cuerpo JSON es requerido"}), 400
        raw_data = parsed_data

        idempotency_key, req_hash, cached = _enforce_idempotency(
            db, payload=raw_data, trace_id=trace_id
        )
        if cached:
            payload, status_code = cached
            return jsonify(payload), status_code

        request_data = PaymentCancelRequest(**raw_data)

        # Cancelar pago
        service = PaymentService(db)
        payment = service.cancel_payment(
            request_data.payment_id,
            request_data.reason
        )

        response_payload = payment.to_dict()
        _maybe_store_idempotency(
            db,
            idempotency_key=idempotency_key,
            req_hash=req_hash,
            payload=response_payload,
            status_code=200,
        )
        return jsonify(response_payload), 200

    except ValidationError as e:
        logger.warning("[%s] Error de validación: %s", trace_id, e.errors())
        payload = {
            "error": "VALIDATION_ERROR",
            "message": "Datos de entrada inválidos",
            "details": e.errors(),
            "trace_id": trace_id,
        }
        _maybe_store_idempotency(
            db,
            idempotency_key=_get_idempotency_key(),
            req_hash=_request_hash(raw_data) if raw_data else None,
            payload=payload,
            status_code=400,
        )
        return jsonify(payload), 400

    except ValueError as e:
        logger.warning("[%s] Error: %s", trace_id, str(e))
        is_not_found = "no encontrado" in str(e).lower()
        status_code = 404 if is_not_found else 400
        payload = {
            "error": "NOT_FOUND" if is_not_found else "BUSINESS_ERROR",
            "message": str(e),
            "trace_id": trace_id,
        }
        _maybe_store_idempotency(
            db,
            idempotency_key=_get_idempotency_key(),
            req_hash=_request_hash(raw_data) if raw_data else None,
            payload=payload,
            status_code=status_code,
        )
        return jsonify(payload), status_code

    except Exception as e:
        logger.error("[%s] Error interno: %s", trace_id, str(e))
        return jsonify(
            {
                "error": "INTERNAL_ERROR",
                "message": "Error cancelando el pago",
                "trace_id": trace_id,
            }
        ), 500


@payment_bp.route("/<payment_id>", methods=["GET"])
@require_auth
def get_payment(payment_id: str):
    """
    GET /api/payments/{payment_id}
    
    Obtiene los detalles de un pago.
    
    Path Parameters:
        payment_id: UUID del pago
        
    Returns:
        200: PaymentResponse
        404: Pago no encontrado
        500: Error del servidor
    """
    db: Session = get_db()
    trace_id = get_trace_id()
    
    try:
        # Validar UUID
        if not validate_uuid(payment_id):
            return jsonify({
                "error": "INVALID_UUID",
                "message": "ID de pago inválido",
                "trace_id": trace_id
            }), 400
        
        # Obtener pago
        service = PaymentService(db)
        payment = service.get_payment(payment_id)
        
        return jsonify(payment.to_dict()), 200
    
    except ValueError as e:
        logger.warning(f"[{trace_id}] Pago no encontrado: {payment_id}")
        return jsonify({
            "error": "NOT_FOUND",
            "message": str(e),
            "trace_id": trace_id
        }), 404
    
    except Exception as e:
        logger.error(f"[{trace_id}] Error interno: {str(e)}")
        return jsonify({
            "error": "INTERNAL_ERROR",
            "message": "Error obteniendo el pago",
            "trace_id": trace_id
        }), 500


@payment_bp.route("/user/<user_id>", methods=["GET"])
@require_auth
def get_user_payments(user_id: str):
    """
    GET /api/payments/user/{user_id}
    
    Obtiene los pagos de un usuario.
    
    Path Parameters:
        user_id: ID del usuario
        
    Query Parameters:
        limit: Límite de resultados (default: 50)
        offset: Offset para paginación (default: 0)
        
    Returns:
        200: PaymentListResponse
        500: Error del servidor
    """
    db: Session = get_db()
    trace_id = get_trace_id()

    try:
        limit, limit_error = _parse_int_query_param(
            "limit",
            default=50,
            min_value=1,
            max_value=100,
        )
        if limit_error:
            return jsonify(
                {
                    "error": "INVALID_PARAMETER",
                    "message": limit_error,
                    "trace_id": trace_id,
                }
            ), 400

        offset, offset_error = _parse_int_query_param(
            "offset",
            default=0,
            min_value=0,
        )
        if offset_error:
            return jsonify(
                {
                    "error": "INVALID_PARAMETER",
                    "message": offset_error,
                    "trace_id": trace_id,
                }
            ), 400

        limit_value = int(limit) if limit is not None else 50
        offset_value = int(offset) if offset is not None else 0

        # Obtener pagos
        service = PaymentService(db)
        payments = service.get_payments_by_user(user_id, limit_value, offset_value)

        return jsonify({
            "payments": [p.to_dict() for p in payments],
            "total": len(payments),
            "limit": limit_value,
            "offset": offset_value
        }), 200

    except Exception as e:
        logger.error("[%s] Error interno: %s", trace_id, str(e))
        return jsonify({
            "error": "INTERNAL_ERROR",
            "message": "Error obteniendo pagos del usuario",
            "trace_id": trace_id
        }), 500


@payment_bp.route("/order/<order_id>", methods=["GET"])
@require_auth
def get_order_payments(order_id: str):
    """
    GET /api/payments/order/{order_id}
    
    Obtiene los pagos de una orden.
    
    Path Parameters:
        order_id: ID de la orden
        
    Returns:
        200: PaymentListResponse
        500: Error del servidor
    """
    db: Session = get_db()
    trace_id = get_trace_id()

    try:
        # Obtener pagos
        service = PaymentService(db)
        payments = service.get_payments_by_order(order_id)

        return jsonify({
            "payments": [p.to_dict() for p in payments],
            "total": len(payments)
        }), 200

    except Exception as e:
        logger.error("[%s] Error interno: %s", trace_id, str(e))
        return jsonify({
            "error": "INTERNAL_ERROR",
            "message": "Error obteniendo pagos de la orden",
            "trace_id": trace_id
        }), 500
