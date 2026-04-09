"""Mutation routes for the order FastAPI service."""

from __future__ import annotations

from fastapi import APIRouter, Depends, Request
from pydantic import ValidationError

from application.dto import CancelOrderRequest, CreateOrderRequest, ShipOrderRequest

from order_fastapi_helpers import (
    is_domain_conflict,
    is_idempotency_conflict,
    json_response,
    parse_json_body,
)
from shared.http import (
    get_idempotency_key,
    idempotency_conflict_payload,
    internal_error_response,
    missing_idempotency_payload,
    validation_error_response,
)


def register_order_mutation_routes(
    router: APIRouter,
    *,
    require_auth,
    get_order_service,
    get_logger,
    create_session,
    create_uow,
) -> None:
    @router.post("")
    async def create_order(request: Request, _user=Depends(require_auth)):
        idempotency_key = get_idempotency_key(request)
        if not idempotency_key:
            return json_response(missing_idempotency_payload(error="MissingIdempotencyKey"), 400)

        order_service = get_order_service()
        route_logger = get_logger()
        db = create_session()
        try:
            uow = create_uow(db)
            cached_response = uow.idempotency.check_idempotency_key(idempotency_key, "POST", "/api/v1/orders")
            if cached_response:
                status_code, body = cached_response
                return json_response(body, status_code)

            data, error_response = await parse_json_body(request, required=True)
            if error_response:
                return error_response

            create_request = CreateOrderRequest(**data)
            order_response = order_service.create_order(create_request, uow)
            response_body = order_response.model_dump()
            uow.idempotency.save_response(idempotency_key, "POST", "/api/v1/orders", 201, response_body)
            uow.commit()
            return json_response(response_body, 201)
        except ValidationError as exc:
            db.rollback()
            return validation_error_response(
                exc,
                error="ValidationError",
            )
        except ValueError as exc:
            db.rollback()
            if is_idempotency_conflict(exc):
                return json_response(
                    idempotency_conflict_payload(error="IdempotencyConflict"),
                    409,
                )
            return json_response({"error": "InvalidRequest", "message": str(exc)}, 400)
        except Exception as exc:
            db.rollback()
            route_logger.error("create_order failed: %s", exc, exc_info=True)
            return internal_error_response(error="InternalServerError", message="No fue posible crear la orden")
        finally:
            db.close()

    @router.post("/{order_id}/pay")
    async def pay_order(order_id: str, request: Request, _user=Depends(require_auth)):
        idempotency_key = get_idempotency_key(request)
        if not idempotency_key:
            return json_response(missing_idempotency_payload(error="MissingIdempotencyKey"), 400)

        order_service = get_order_service()
        route_logger = get_logger()
        db = create_session()
        try:
            uow = create_uow(db)
            path = f"/api/v1/orders/{order_id}/pay"
            cached_response = uow.idempotency.check_idempotency_key(idempotency_key, "POST", path)
            if cached_response:
                status_code, body = cached_response
                return json_response(body, status_code)

            order_response = order_service.pay_order(order_id, uow)
            response_body = order_response.model_dump()
            uow.idempotency.save_response(idempotency_key, "POST", path, 200, response_body)
            uow.commit()
            return json_response(response_body, 200)
        except ValueError as exc:
            db.rollback()
            if is_idempotency_conflict(exc):
                return json_response(
                    idempotency_conflict_payload(error="IdempotencyConflict"),
                    409,
                )
            return json_response({"error": "NotFound", "message": str(exc)}, 404)
        except Exception as exc:
            db.rollback()
            if is_domain_conflict(exc):
                return json_response({"error": "PaymentConflict", "message": str(exc)}, 409)
            route_logger.error("pay_order failed: %s", exc, exc_info=True)
            return internal_error_response(error="PaymentError", message="No fue posible procesar el pago")
        finally:
            db.close()

    @router.post("/{order_id}/ship")
    async def ship_order(order_id: str, request: Request, _user=Depends(require_auth)):
        idempotency_key = get_idempotency_key(request)
        if not idempotency_key:
            return json_response(missing_idempotency_payload(error="MissingIdempotencyKey"), 400)

        order_service = get_order_service()
        route_logger = get_logger()
        db = create_session()
        try:
            uow = create_uow(db)
            path = f"/api/v1/orders/{order_id}/ship"
            cached_response = uow.idempotency.check_idempotency_key(idempotency_key, "POST", path)
            if cached_response:
                status_code, body = cached_response
                return json_response(body, status_code)

            data, error_response = await parse_json_body(request, required=False)
            if error_response:
                return error_response

            ship_request = ShipOrderRequest(**data)
            order_response = order_service.ship_order(order_id, uow, carrier=ship_request.carrier)
            response_body = order_response.model_dump()
            uow.idempotency.save_response(idempotency_key, "POST", path, 200, response_body)
            uow.commit()
            return json_response(response_body, 200)
        except ValidationError as exc:
            db.rollback()
            return validation_error_response(
                exc,
                error="ValidationError",
            )
        except ValueError as exc:
            db.rollback()
            if is_idempotency_conflict(exc):
                return json_response(
                    idempotency_conflict_payload(error="IdempotencyConflict"),
                    409,
                )
            return json_response({"error": "NotFound", "message": str(exc)}, 404)
        except Exception as exc:
            db.rollback()
            if is_domain_conflict(exc):
                return json_response({"error": "ShippingConflict", "message": str(exc)}, 409)
            route_logger.error("ship_order failed: %s", exc, exc_info=True)
            return internal_error_response(error="ShippingError", message="No fue posible enviar la orden")
        finally:
            db.close()

    @router.post("/{order_id}/cancel")
    async def cancel_order(order_id: str, request: Request, _user=Depends(require_auth)):
        idempotency_key = get_idempotency_key(request)
        if not idempotency_key:
            return json_response(missing_idempotency_payload(error="MissingIdempotencyKey"), 400)

        order_service = get_order_service()
        route_logger = get_logger()
        db = create_session()
        try:
            uow = create_uow(db)
            path = f"/api/v1/orders/{order_id}/cancel"
            cached_response = uow.idempotency.check_idempotency_key(idempotency_key, "POST", path)
            if cached_response:
                status_code, body = cached_response
                return json_response(body, status_code)

            data, error_response = await parse_json_body(request, required=False)
            if error_response:
                return error_response

            cancel_request = CancelOrderRequest(**data)
            order_response = order_service.cancel_order(order_id, uow, reason=cancel_request.reason)
            response_body = order_response.model_dump()
            uow.idempotency.save_response(idempotency_key, "POST", path, 200, response_body)
            uow.commit()
            return json_response(response_body, 200)
        except ValidationError as exc:
            db.rollback()
            return validation_error_response(
                exc,
                error="ValidationError",
            )
        except ValueError as exc:
            db.rollback()
            if is_idempotency_conflict(exc):
                return json_response(
                    idempotency_conflict_payload(error="IdempotencyConflict"),
                    409,
                )
            return json_response({"error": "NotFound", "message": str(exc)}, 404)
        except Exception as exc:
            db.rollback()
            if is_domain_conflict(exc):
                return json_response({"error": "CancellationConflict", "message": str(exc)}, 409)
            route_logger.error("cancel_order failed: %s", exc, exc_info=True)
            return internal_error_response(error="CancellationError", message="No fue posible cancelar la orden")
        finally:
            db.close()
