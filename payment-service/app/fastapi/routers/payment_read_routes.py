"""Endpoints de lectura para pagos."""

from __future__ import annotations

import logging

from fastapi import APIRouter, Depends, Request
from sqlalchemy.orm import Session

from ...utils.validators import validate_uuid
from ..dependencies import get_db, parse_int_query_param, require_auth
from shared.http import error_response, internal_error_response, json_response


logger = logging.getLogger(__name__)


def register_payment_read_routes(router: APIRouter, *, trace_id_getter, payment_service_factory) -> None:
    @router.get("/{payment_id}")
    async def get_payment(payment_id: str, request: Request, db: Session = Depends(get_db), _user=Depends(require_auth)):
        if not validate_uuid(payment_id):
            return error_response(
                error="INVALID_UUID",
                message="ID de pago invalido",
                status_code=400,
                trace_id=trace_id_getter(request),
            )
        try:
            payment = payment_service_factory(db).get_payment(payment_id)
            return json_response(payment.to_dict(), 200)
        except ValueError as exc:
            return error_response(
                error="NOT_FOUND",
                message=str(exc),
                status_code=404,
                trace_id=trace_id_getter(request),
            )
        except Exception as exc:
            logger.error("[%s] Error interno: %s", trace_id_getter(request), str(exc))
            return internal_error_response(
                trace_id=trace_id_getter(request),
                message="Error obteniendo el pago",
            )

    @router.get("/user/{user_id}")
    async def get_user_payments(user_id: str, request: Request, db: Session = Depends(get_db), _user=Depends(require_auth)):
        limit, limit_error = parse_int_query_param(request.query_params.get("limit"), default=50, min_value=1, max_value=100)
        if limit_error:
            return error_response(
                error="INVALID_PARAMETER",
                message=limit_error,
                status_code=400,
                trace_id=trace_id_getter(request),
            )
        offset, offset_error = parse_int_query_param(request.query_params.get("offset"), default=0, min_value=0)
        if offset_error:
            return error_response(
                error="INVALID_PARAMETER",
                message=offset_error,
                status_code=400,
                trace_id=trace_id_getter(request),
            )
        try:
            payments = payment_service_factory(db).get_payments_by_user(user_id, int(limit or 50), int(offset or 0))
            return {"payments": [p.to_dict() for p in payments], "total": len(payments), "limit": int(limit or 50), "offset": int(offset or 0)}
        except Exception as exc:
            logger.error("[%s] Error interno: %s", trace_id_getter(request), str(exc))
            return internal_error_response(
                trace_id=trace_id_getter(request),
                message="Error obteniendo pagos del usuario",
            )

    @router.get("/order/{order_id}")
    async def get_order_payments(order_id: str, request: Request, db: Session = Depends(get_db), _user=Depends(require_auth)):
        try:
            payments = payment_service_factory(db).get_payments_by_order(order_id)
            return {"payments": [p.to_dict() for p in payments], "total": len(payments)}
        except Exception as exc:
            logger.error("[%s] Error interno: %s", trace_id_getter(request), str(exc))
            return internal_error_response(
                trace_id=trace_id_getter(request),
                message="Error obteniendo pagos de la orden",
            )
