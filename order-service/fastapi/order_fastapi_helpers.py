"""Shared helpers for the order FastAPI service."""

from __future__ import annotations

from typing import Any

from fastapi import Request
from domain.value_objects import OrderStatus
from shared.http import JsonBodyError, get_idempotency_key, json_response, parse_int_query_value, parse_json_object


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
async def parse_json_body(request: Request, *, required: bool) -> tuple[dict[str, Any], JSONResponse | None]:
    try:
        payload = await parse_json_object(
            request,
            required=required,
            missing_message="El cuerpo es requerido",
        )
    except JsonBodyError as exc:
        return {}, json_response({"error": "InvalidJSON", "message": str(exc)}, 400)
    return payload, None

def is_idempotency_conflict(exc: ValueError) -> bool:
    message = str(exc).lower()
    return "idempotencia" in message or "idempotency" in message


def is_domain_conflict(exc: Exception) -> bool:
    conflict_class_names = {
        "DomainException",
        "InvalidOrderStateTransition",
        "OrderAlreadyCancelled",
        "OrderCannotBeCancelled",
        "InvalidOrderTotal",
    }
    return any(base.__name__ in conflict_class_names for base in type(exc).__mro__)


def parse_positive_int_query_param(
    request: Request,
    name: str,
    *,
    default: int,
    min_value: int = 1,
    max_value: int | None = None,
) -> tuple[int, str | None]:
    value, error = parse_int_query_value(
        request.query_params.get(name),
        default=default,
        min_value=min_value,
        max_value=max_value,
        invalid_message=f"Parametro '{name}' debe ser un entero valido",
        min_message_template=f"Parametro '{name}' debe ser >= {{min_value}}",
        max_message_template=f"Parametro '{name}' debe ser <= {{max_value}}",
    )
    if value is None:
        return default, error
    return value, error


def build_status_catalog() -> list[dict[str, object]]:
    catalog: list[dict[str, object]] = []
    for state in PUBLIC_ORDER_STATUSES:
        next_states = [
            candidate.value
            for candidate in OrderStatus
            if state.can_transition_to(candidate) and candidate not in INTERNAL_ORDER_STATUSES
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


def build_internal_status_catalog() -> list[dict[str, object]]:
    catalog: list[dict[str, object]] = []
    for state in OrderStatus:
        next_states = [candidate.value for candidate in OrderStatus if state.can_transition_to(candidate)]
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
