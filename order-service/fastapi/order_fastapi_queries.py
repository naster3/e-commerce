"""Query routes for the order FastAPI service."""

from __future__ import annotations

from fastapi import APIRouter, Depends, Request, Response

from domain.value_objects import OrderStatus

from order_fastapi_helpers import (
    PUBLIC_ORDER_STATUSES,
    build_internal_status_catalog,
    build_status_catalog,
    json_response,
    parse_positive_int_query_param,
)


def register_order_query_routes(
    router: APIRouter,
    *,
    require_auth,
    require_internal_roles,
    get_order_service,
    create_session,
) -> None:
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
