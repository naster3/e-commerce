"""Order FastAPI routes."""

from __future__ import annotations

from fastapi import APIRouter, Depends, Request, Response
from pydantic import ValidationError

from application.dto import CancelOrderRequest, CreateOrderRequest, ShipOrderRequest
from domain.value_objects import OrderStatus

from order_fastapi_helpers import (
    PUBLIC_ORDER_STATUSES,
    build_internal_status_catalog,
    build_status_catalog,
    get_idempotency_key,
    is_domain_conflict,
    is_idempotency_conflict,
    json_response,
    parse_json_body,
    parse_positive_int_query_param,
)


def create_orders_router(
    *,
    require_auth,
    require_internal_roles,
    get_order_service,
    get_logger,
    create_session,
    create_uow,
) -> APIRouter:
    router = APIRouter(prefix="/api/v1/orders", tags=["orders"])

    @router.post("")
    async def create_order(request: Request, _user=Depends(require_auth)):
        idempotency_key = get_idempotency_key(request)
        if not idempotency_key:
            return json_response(
                {"error": "MissingIdempotencyKey", "message": "Header Idempotency-Key es requerido"},
                400,
            )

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
            return json_response(
                {"error": "ValidationError", "message": "Datos de entrada invalidos", "details": exc.errors()},
                400,
            )
        except ValueError as exc:
            db.rollback()
            if is_idempotency_conflict(exc):
                return json_response(
                    {
                        "error": "IdempotencyConflict",
                        "message": "La clave de idempotencia ya fue usada para otra solicitud",
                    },
                    409,
                )
            return json_response({"error": "InvalidRequest", "message": str(exc)}, 400)
        except Exception as exc:
            db.rollback()
            route_logger.error("create_order failed: %s", exc, exc_info=True)
            return json_response({"error": "InternalServerError", "message": "No fue posible crear la orden"}, 500)
        finally:
            db.close()

    @router.post("/{order_id}/pay")
    async def pay_order(order_id: str, request: Request, _user=Depends(require_auth)):
        idempotency_key = get_idempotency_key(request)
        if not idempotency_key:
            return json_response(
                {"error": "MissingIdempotencyKey", "message": "Header Idempotency-Key es requerido"},
                400,
            )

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
                    {
                        "error": "IdempotencyConflict",
                        "message": "La clave de idempotencia ya fue usada para otra solicitud",
                    },
                    409,
                )
            return json_response({"error": "NotFound", "message": str(exc)}, 404)
        except Exception as exc:
            db.rollback()
            if is_domain_conflict(exc):
                return json_response({"error": "PaymentConflict", "message": str(exc)}, 409)
            route_logger.error("pay_order failed: %s", exc, exc_info=True)
            return json_response({"error": "PaymentError", "message": "No fue posible procesar el pago"}, 500)
        finally:
            db.close()

    @router.post("/{order_id}/ship")
    async def ship_order(order_id: str, request: Request, _user=Depends(require_auth)):
        idempotency_key = get_idempotency_key(request)
        if not idempotency_key:
            return json_response(
                {"error": "MissingIdempotencyKey", "message": "Header Idempotency-Key es requerido"},
                400,
            )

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
            return json_response(
                {"error": "ValidationError", "message": "Datos de entrada invalidos", "details": exc.errors()},
                400,
            )
        except ValueError as exc:
            db.rollback()
            if is_idempotency_conflict(exc):
                return json_response(
                    {
                        "error": "IdempotencyConflict",
                        "message": "La clave de idempotencia ya fue usada para otra solicitud",
                    },
                    409,
                )
            return json_response({"error": "NotFound", "message": str(exc)}, 404)
        except Exception as exc:
            db.rollback()
            if is_domain_conflict(exc):
                return json_response({"error": "ShippingConflict", "message": str(exc)}, 409)
            route_logger.error("ship_order failed: %s", exc, exc_info=True)
            return json_response({"error": "ShippingError", "message": "No fue posible enviar la orden"}, 500)
        finally:
            db.close()

    @router.post("/{order_id}/cancel")
    async def cancel_order(order_id: str, request: Request, _user=Depends(require_auth)):
        idempotency_key = get_idempotency_key(request)
        if not idempotency_key:
            return json_response(
                {"error": "MissingIdempotencyKey", "message": "Header Idempotency-Key es requerido"},
                400,
            )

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
            return json_response(
                {"error": "ValidationError", "message": "Datos de entrada invalidos", "details": exc.errors()},
                400,
            )
        except ValueError as exc:
            db.rollback()
            if is_idempotency_conflict(exc):
                return json_response(
                    {
                        "error": "IdempotencyConflict",
                        "message": "La clave de idempotencia ya fue usada para otra solicitud",
                    },
                    409,
                )
            return json_response({"error": "NotFound", "message": str(exc)}, 404)
        except Exception as exc:
            db.rollback()
            if is_domain_conflict(exc):
                return json_response({"error": "CancellationConflict", "message": str(exc)}, 409)
            route_logger.error("cancel_order failed: %s", exc, exc_info=True)
            return json_response({"error": "CancellationError", "message": "No fue posible cancelar la orden"}, 500)
        finally:
            db.close()

    @router.get("/statuses")
    async def list_order_statuses(_user=Depends(require_auth)):
        return json_response({"statuses": build_status_catalog()}, 200)

    @router.get("/statuses/internal")
    async def list_order_statuses_internal(_user=Depends(require_internal_roles)):
        return json_response({"statuses": build_internal_status_catalog()}, 200)

    @router.get("")
    async def list_orders(request: Request, response: Response, _user=Depends(require_auth)):
        order_service = get_order_service()
        db = create_session()
        try:
            status = request.query_params.get("status")
            if status:
                try:
                    parsed_status = OrderStatus(status)
                    if parsed_status not in PUBLIC_ORDER_STATUSES:
                        raise ValueError()
                except ValueError:
                    valid_statuses = [state.value for state in PUBLIC_ORDER_STATUSES]
                    return json_response(
                        {
                            "error": "InvalidParameter",
                            "message": "Parametro 'status' invalido",
                            "valid_statuses": valid_statuses,
                        },
                        400,
                    )

            customer_email = request.query_params.get("customer_email")
            page, page_error = parse_positive_int_query_param(request, "page", default=1, min_value=1)
            if page_error:
                return json_response({"error": "InvalidParameter", "message": page_error}, 400)

            page_size, page_size_error = parse_positive_int_query_param(
                request,
                "page_size",
                default=20,
                min_value=1,
                max_value=100,
            )
            if page_size_error:
                return json_response({"error": "InvalidParameter", "message": page_size_error}, 400)

            result = order_service.list_orders(
                db,
                status=status,
                customer_email=customer_email,
                page=page,
                page_size=page_size,
            )
            payload = result.model_dump()
            response.headers["X-Total-Count"] = str(result.total)
            return payload
        except ValueError as exc:
            return json_response({"error": "InvalidParameter", "message": str(exc)}, 400)
        finally:
            db.close()

    @router.get("/{order_id}")
    async def get_order(order_id: str, _user=Depends(require_auth)):
        order_service = get_order_service()
        db = create_session()
        try:
            order = order_service.get_order(order_id, db)
            if not order:
                return json_response({"error": "NotFound", "message": f"Orden {order_id} no encontrada"}, 404)
            return order.model_dump()
        finally:
            db.close()

    @router.get("/{order_id}/timeline")
    async def get_order_timeline(order_id: str, _user=Depends(require_auth)):
        order_service = get_order_service()
        db = create_session()
        try:
            events = order_service.get_order_timeline(order_id, db)
            return {"orderId": order_id, "events": events}
        finally:
            db.close()

    return router
