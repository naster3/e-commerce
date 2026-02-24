"""Query routes for order reads."""

from __future__ import annotations

from flask import jsonify, request

from api.orders_blueprint import orders_bp
from api.orders_common import parse_positive_int_query_param
from api.orders_routes.deps import create_session, get_order_service
from domain.value_objects import OrderStatus
from infrastructure.auth import require_auth, require_roles


STATUS_LABELS = {
    OrderStatus.CREATED: "Creada",
    OrderStatus.PENDING_PAYMENT: "Pendiente de pago",
    OrderStatus.PAID: "Pagada",
    OrderStatus.FULFILLMENT_IN_PROGRESS: "En preparacion",
    OrderStatus.SHIPPED: "Enviada",
    OrderStatus.DELIVERED: "Entregada",
    OrderStatus.CANCELLED: "Cancelada",
}

INTERNAL_ORDER_STATUSES = {OrderStatus.DELIVERED}
PUBLIC_ORDER_STATUSES = [state for state in OrderStatus if state not in INTERNAL_ORDER_STATUSES]

def _build_status_catalog() -> list[dict[str, object]]:
    visible_states = PUBLIC_ORDER_STATUSES
    catalog: list[dict[str, object]] = []
    for state in visible_states:
        next_states = [
            candidate.value
            for candidate in OrderStatus
            if state.can_transition_to(candidate)
            and candidate not in INTERNAL_ORDER_STATUSES
        ]
        catalog.append(
            {
                "value": state.value,
                "label": STATUS_LABELS.get(state, state.value),
                "terminal": len(next_states) == 0,
                "next": next_states,
                "internal": False,
            }
        )
    return catalog


def _build_internal_status_catalog() -> list[dict[str, object]]:
    catalog: list[dict[str, object]] = []
    for state in OrderStatus:
        next_states = [
            candidate.value
            for candidate in OrderStatus
            if state.can_transition_to(candidate)
        ]
        catalog.append(
            {
                "value": state.value,
                "label": STATUS_LABELS.get(state, state.value),
                "terminal": len(next_states) == 0,
                "next": next_states,
                "internal": state in INTERNAL_ORDER_STATUSES,
            }
        )
    return catalog


@orders_bp.route("/statuses", methods=["GET"])
@require_auth
def list_order_statuses():
    """GET /api/v1/orders/statuses - Available order statuses and transitions."""
    return jsonify({"statuses": _build_status_catalog()}), 200


@orders_bp.route("/statuses/internal", methods=["GET"])
@require_roles("admin", "service")
def list_order_statuses_internal():
    """GET /api/v1/orders/statuses/internal - Internal-only statuses and transitions."""
    return jsonify({"statuses": _build_internal_status_catalog()}), 200


@orders_bp.route("", methods=["GET"])
@require_auth
def list_orders():
    """GET /api/v1/orders - List orders with filters and pagination."""
    order_service = get_order_service()
    db = create_session()
    try:
        allowed_statuses = PUBLIC_ORDER_STATUSES

        status = request.args.get("status")
        if status:
            try:
                parsed_status = OrderStatus(status)
                if parsed_status not in allowed_statuses:
                    raise ValueError()
            except ValueError:
                valid_statuses = [state.value for state in allowed_statuses]
                return (
                    jsonify(
                        {
                            "error": "InvalidParameter",
                            "message": "Parametro 'status' invalido",
                            "valid_statuses": valid_statuses,
                        }
                    ),
                    400,
                )

        customer_email = request.args.get("customer_email")
        page, page_error = parse_positive_int_query_param(
            "page",
            default=1,
            min_value=1,
        )
        if page_error:
            return jsonify({"error": "InvalidParameter", "message": page_error}), 400

        page_size, page_size_error = parse_positive_int_query_param(
            "page_size",
            default=20,
            min_value=1,
            max_value=100,
        )
        if page_size_error:
            return jsonify({"error": "InvalidParameter", "message": page_size_error}), 400

        response = order_service.list_orders(
            db,
            status=status,
            customer_email=customer_email,
            page=page,
            page_size=page_size,
        )

        result = response.model_dump()
        return jsonify(result), 200, {"X-Total-Count": str(response.total)}

    except ValueError as exc:
        return jsonify({"error": "InvalidParameter", "message": str(exc)}), 400
    finally:
        db.close()


@orders_bp.route("/<order_id>", methods=["GET"])
@require_auth
def get_order(order_id: str):
    """GET /api/v1/orders/:orderId - Get order details."""
    order_service = get_order_service()
    db = create_session()
    try:
        order = order_service.get_order(order_id, db)
        if not order:
            return (
                jsonify(
                    {
                        "error": "NotFound",
                        "message": f"Orden {order_id} no encontrada",
                    }
                ),
                404,
            )
        return jsonify(order.model_dump()), 200
    finally:
        db.close()


@orders_bp.route("/<order_id>/timeline", methods=["GET"])
@require_auth
def get_order_timeline(order_id: str):
    """GET /api/v1/orders/:orderId/timeline - Get order event timeline."""
    order_service = get_order_service()
    db = create_session()
    try:
        events = order_service.get_order_timeline(order_id, db)
        return jsonify({"orderId": order_id, "events": events}), 200
    finally:
        db.close()
