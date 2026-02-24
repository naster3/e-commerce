"""Command routes for order mutations."""

from __future__ import annotations

from flask import jsonify
from pydantic import ValidationError

from api.orders_blueprint import orders_bp
from api.orders_common import get_idempotency_key, is_idempotency_conflict, parse_json_body
from api.orders_routes.deps import create_session, create_uow, get_logger, get_order_service
from application.dto import CancelOrderRequest, CreateOrderRequest, ShipOrderRequest
from infrastructure.auth import require_auth


@orders_bp.route("", methods=["POST"])
@require_auth
def create_order():
    """POST /api/v1/orders - Create a new order."""
    idempotency_key = get_idempotency_key()
    if not idempotency_key:
        return (
            jsonify(
                {
                    "error": "MissingIdempotencyKey",
                    "message": "Header Idempotency-Key es requerido",
                }
            ),
            400,
        )

    order_service = get_order_service()
    logger = get_logger()
    db = create_session()
    try:
        uow = create_uow(db)

        cached_response = uow.idempotency.check_idempotency_key(
            idempotency_key,
            "POST",
            "/api/v1/orders",
        )
        if cached_response:
            status, body = cached_response
            return jsonify(body), status

        data, error_response = parse_json_body(required=True)
        if error_response:
            payload, status_code = error_response
            return jsonify(payload), status_code

        create_request = CreateOrderRequest(**data)
        order_response = order_service.create_order(create_request, uow)

        response_body = order_response.model_dump()
        uow.idempotency.save_response(
            idempotency_key,
            "POST",
            "/api/v1/orders",
            201,
            response_body,
        )

        uow.commit()
        return jsonify(response_body), 201

    except ValidationError as exc:
        db.rollback()
        return (
            jsonify(
                {
                    "error": "ValidationError",
                    "message": "Datos de entrada invalidos",
                    "details": exc.errors(),
                }
            ),
            400,
        )
    except ValueError as exc:
        db.rollback()
        if is_idempotency_conflict(exc):
            return (
                jsonify(
                    {
                        "error": "IdempotencyConflict",
                        "message": "La clave de idempotencia ya fue usada para otra solicitud",
                    }
                ),
                409,
            )
        return jsonify({"error": "InvalidRequest", "message": str(exc)}), 400
    except Exception as exc:
        db.rollback()
        logger.error("create_order failed: %s", exc, exc_info=True)
        return (
            jsonify(
                {
                    "error": "InternalServerError",
                    "message": "No fue posible crear la orden",
                }
            ),
            500,
        )
    finally:
        db.close()


@orders_bp.route("/<order_id>/pay", methods=["POST"])
@require_auth
def pay_order(order_id: str):
    """POST /api/v1/orders/:orderId/pay - Process order payment."""
    idempotency_key = get_idempotency_key()
    if not idempotency_key:
        return (
            jsonify(
                {
                    "error": "MissingIdempotencyKey",
                    "message": "Header Idempotency-Key es requerido",
                }
            ),
            400,
        )

    order_service = get_order_service()
    logger = get_logger()
    db = create_session()
    try:
        uow = create_uow(db)
        path = f"/api/v1/orders/{order_id}/pay"

        cached_response = uow.idempotency.check_idempotency_key(
            idempotency_key,
            "POST",
            path,
        )
        if cached_response:
            status, body = cached_response
            return jsonify(body), status

        order_response = order_service.pay_order(order_id, uow)
        response_body = order_response.model_dump()
        uow.idempotency.save_response(
            idempotency_key,
            "POST",
            path,
            200,
            response_body,
        )
        uow.commit()
        return jsonify(response_body), 200

    except ValueError as exc:
        db.rollback()
        if is_idempotency_conflict(exc):
            return (
                jsonify(
                    {
                        "error": "IdempotencyConflict",
                        "message": "La clave de idempotencia ya fue usada para otra solicitud",
                    }
                ),
                409,
            )
        return jsonify({"error": "NotFound", "message": str(exc)}), 404
    except Exception as exc:
        db.rollback()
        logger.error("pay_order failed: %s", exc, exc_info=True)
        return (
            jsonify(
                {
                    "error": "PaymentError",
                    "message": "No fue posible procesar el pago",
                }
            ),
            409,
        )
    finally:
        db.close()


@orders_bp.route("/<order_id>/ship", methods=["POST"])
@require_auth
def ship_order(order_id: str):
    """POST /api/v1/orders/:orderId/ship - Mark order as shipped."""
    idempotency_key = get_idempotency_key()
    if not idempotency_key:
        return (
            jsonify(
                {
                    "error": "MissingIdempotencyKey",
                    "message": "Header Idempotency-Key es requerido",
                }
            ),
            400,
        )

    order_service = get_order_service()
    logger = get_logger()
    db = create_session()
    try:
        uow = create_uow(db)
        path = f"/api/v1/orders/{order_id}/ship"

        cached_response = uow.idempotency.check_idempotency_key(
            idempotency_key,
            "POST",
            path,
        )
        if cached_response:
            status, body = cached_response
            return jsonify(body), status

        data, error_response = parse_json_body(required=False)
        if error_response:
            payload, status_code = error_response
            return jsonify(payload), status_code

        ship_request = ShipOrderRequest(**data)
        order_response = order_service.ship_order(
            order_id,
            uow,
            carrier=ship_request.carrier,
        )

        response_body = order_response.model_dump()
        uow.idempotency.save_response(
            idempotency_key,
            "POST",
            path,
            200,
            response_body,
        )
        uow.commit()
        return jsonify(response_body), 200

    except ValidationError as exc:
        db.rollback()
        return (
            jsonify(
                {
                    "error": "ValidationError",
                    "message": "Datos de entrada invalidos",
                    "details": exc.errors(),
                }
            ),
            400,
        )
    except ValueError as exc:
        db.rollback()
        if is_idempotency_conflict(exc):
            return (
                jsonify(
                    {
                        "error": "IdempotencyConflict",
                        "message": "La clave de idempotencia ya fue usada para otra solicitud",
                    }
                ),
                409,
            )
        return jsonify({"error": "NotFound", "message": str(exc)}), 404
    except Exception as exc:
        db.rollback()
        logger.error("ship_order failed: %s", exc, exc_info=True)
        return (
            jsonify(
                {
                    "error": "ShippingError",
                    "message": "No fue posible enviar la orden",
                }
            ),
            409,
        )
    finally:
        db.close()


@orders_bp.route("/<order_id>/cancel", methods=["POST"])
@require_auth
def cancel_order(order_id: str):
    """POST /api/v1/orders/:orderId/cancel - Cancel an order."""
    idempotency_key = get_idempotency_key()
    if not idempotency_key:
        return (
            jsonify(
                {
                    "error": "MissingIdempotencyKey",
                    "message": "Header Idempotency-Key es requerido",
                }
            ),
            400,
        )

    order_service = get_order_service()
    logger = get_logger()
    db = create_session()
    try:
        uow = create_uow(db)
        path = f"/api/v1/orders/{order_id}/cancel"

        cached_response = uow.idempotency.check_idempotency_key(
            idempotency_key,
            "POST",
            path,
        )
        if cached_response:
            status, body = cached_response
            return jsonify(body), status

        data, error_response = parse_json_body(required=False)
        if error_response:
            payload, status_code = error_response
            return jsonify(payload), status_code

        cancel_request = CancelOrderRequest(**data)
        order_response = order_service.cancel_order(
            order_id,
            uow,
            reason=cancel_request.reason,
        )

        response_body = order_response.model_dump()
        uow.idempotency.save_response(
            idempotency_key,
            "POST",
            path,
            200,
            response_body,
        )
        uow.commit()
        return jsonify(response_body), 200

    except ValidationError as exc:
        db.rollback()
        return (
            jsonify(
                {
                    "error": "ValidationError",
                    "message": "Datos de entrada invalidos",
                    "details": exc.errors(),
                }
            ),
            400,
        )
    except ValueError as exc:
        db.rollback()
        if is_idempotency_conflict(exc):
            return (
                jsonify(
                    {
                        "error": "IdempotencyConflict",
                        "message": "La clave de idempotencia ya fue usada para otra solicitud",
                    }
                ),
                409,
            )
        return jsonify({"error": "NotFound", "message": str(exc)}), 404
    except Exception as exc:
        db.rollback()
        logger.error("cancel_order failed: %s", exc, exc_info=True)
        return (
            jsonify(
                {
                    "error": "CancellationError",
                    "message": "No fue posible cancelar la orden",
                }
            ),
            409,
        )
    finally:
        db.close()
