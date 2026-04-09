"""Shared helpers for the order FastAPI service."""

from __future__ import annotations

from typing import Any

from fastapi import Request
from fastapi.responses import JSONResponse

from domain.value_objects import OrderStatus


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


def json_response(payload: dict[str, Any], status_code: int = 200, headers: dict[str, str] | None = None):
    response = JSONResponse(content=payload, status_code=status_code)
    if headers:
        for key, value in headers.items():
            response.headers[key] = value
    return response


async def parse_json_body(request: Request, *, required: bool) -> tuple[dict[str, Any], JSONResponse | None]:
    if not required and not request.headers.get("content-length"):
        return {}, None

    try:
        payload = await request.json()
    except Exception:
        return {}, json_response({"error": "InvalidJSON", "message": "El cuerpo debe ser un JSON valido"}, 400)

    if payload is None:
        if not required:
            return {}, None
        return {}, json_response({"error": "InvalidJSON", "message": "El cuerpo es requerido"}, 400)

    if not isinstance(payload, dict):
        return {}, json_response({"error": "InvalidJSON", "message": "El cuerpo JSON debe ser un objeto"}, 400)

    return payload, None


def get_idempotency_key(request: Request) -> str | None:
    return request.headers.get("Idempotency-Key")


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
    raw = request.query_params.get(name)
    if raw in (None, ""):
        return default, None

    try:
        value = int(raw)
    except ValueError:
        return default, f"Parametro '{name}' debe ser un entero valido"

    if value < min_value:
        return default, f"Parametro '{name}' debe ser >= {min_value}"
    if max_value is not None and value > max_value:
        return default, f"Parametro '{name}' debe ser <= {max_value}"
    return value, None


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
