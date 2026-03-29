"""Payment CRUD and mutation routes for native FastAPI payment service."""

from __future__ import annotations

import logging
from typing import Any

from fastapi import APIRouter, Depends, Request
from fastapi.responses import JSONResponse
from pydantic import ValidationError
from sqlalchemy.orm import Session

from ...schemas import (
    PaymentCancelRequest,
    PaymentConfirmRequest,
    PaymentCreateRequest,
    PaymentRefundRequest,
)
from ...services import PaymentService
from ...utils.validators import validate_uuid
from ..dependencies import (
    enforce_idempotency,
    get_db,
    maybe_store_idempotency,
    parse_int_query_param,
    parse_json_body,
    request_hash,
    require_auth,
)


logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api/payments", tags=["payments"])


def _trace_id(request: Request) -> str | None:
    return getattr(request.state, "trace_id", None)


@router.post("/create")
async def create_payment(request: Request, db: Session = Depends(get_db), _user=Depends(require_auth)):
    raw_data: dict[str, Any] = {}
    try:
        parsed_data, json_error = await parse_json_body(request, required=True)
        if json_error:
            payload, status_code = json_error
            return JSONResponse(status_code=status_code, content=payload)
        raw_data = parsed_data or {}

        idempotency_key, req_hash, cached = enforce_idempotency(db, request=request, payload=raw_data)
        if cached:
            payload, status_code = cached
            return JSONResponse(status_code=status_code, content=payload)

        request_data = PaymentCreateRequest(**raw_data)
        payment = PaymentService(db).create_payment(request_data, _trace_id(request))
        response_payload = payment.to_dict()
        maybe_store_idempotency(
            db,
            request=request,
            idempotency_key=idempotency_key,
            req_hash=req_hash,
            payload=response_payload,
            status_code=201,
        )
        return JSONResponse(status_code=201, content=response_payload)
    except ValidationError as exc:
        payload = {
            "error": "VALIDATION_ERROR",
            "message": "Datos de entrada invalidos",
            "details": exc.errors(),
            "trace_id": _trace_id(request),
        }
        maybe_store_idempotency(
            db,
            request=request,
            idempotency_key=request.headers.get("Idempotency-Key"),
            req_hash=request_hash(raw_data) if raw_data else None,
            payload=payload,
            status_code=400,
        )
        return JSONResponse(status_code=400, content=payload)
    except ValueError as exc:
        payload = {"error": "BUSINESS_ERROR", "message": str(exc), "trace_id": _trace_id(request)}
        maybe_store_idempotency(
            db,
            request=request,
            idempotency_key=request.headers.get("Idempotency-Key"),
            req_hash=request_hash(raw_data) if raw_data else None,
            payload=payload,
            status_code=400,
        )
        return JSONResponse(status_code=400, content=payload)
    except Exception as exc:
        logger.error("[%s] Error interno: %s", _trace_id(request), str(exc))
        return JSONResponse(
            status_code=500,
            content={
                "error": "INTERNAL_ERROR",
                "message": "Error procesando el pago",
                "trace_id": _trace_id(request),
            },
        )


@router.post("/confirm")
async def confirm_payment(request: Request, db: Session = Depends(get_db), _user=Depends(require_auth)):
    raw_data: dict[str, Any] = {}
    try:
        parsed_data, json_error = await parse_json_body(request, required=True)
        if json_error:
            payload, status_code = json_error
            return JSONResponse(status_code=status_code, content=payload)
        raw_data = parsed_data or {}

        idempotency_key, req_hash, cached = enforce_idempotency(db, request=request, payload=raw_data)
        if cached:
            payload, status_code = cached
            return JSONResponse(status_code=status_code, content=payload)

        request_data = PaymentConfirmRequest(**raw_data)
        payment = PaymentService(db).confirm_payment(
            request_data.payment_id,
            request_data.payment_method_token,
        )
        response_payload = payment.to_dict()
        maybe_store_idempotency(db, request=request, idempotency_key=idempotency_key, req_hash=req_hash, payload=response_payload, status_code=200)
        return JSONResponse(status_code=200, content=response_payload)
    except ValidationError as exc:
        payload = {"error": "VALIDATION_ERROR", "message": "Datos de entrada invalidos", "details": exc.errors(), "trace_id": _trace_id(request)}
        return JSONResponse(status_code=400, content=payload)
    except ValueError as exc:
        is_not_found = "no encontrado" in str(exc).lower()
        return JSONResponse(
            status_code=404 if is_not_found else 400,
            content={
                "error": "NOT_FOUND" if is_not_found else "BUSINESS_ERROR",
                "message": str(exc),
                "trace_id": _trace_id(request),
            },
        )
    except Exception as exc:
        logger.error("[%s] Error interno: %s", _trace_id(request), str(exc))
        return JSONResponse(status_code=500, content={"error": "INTERNAL_ERROR", "message": "Error confirmando el pago", "trace_id": _trace_id(request)})


@router.post("/refund")
async def refund_payment(request: Request, db: Session = Depends(get_db), _user=Depends(require_auth)):
    try:
        parsed_data, json_error = await parse_json_body(request, required=True)
        if json_error:
            payload, status_code = json_error
            return JSONResponse(status_code=status_code, content=payload)
        request_data = PaymentRefundRequest(**(parsed_data or {}))
        refund_amount = float(request_data.amount) if request_data.amount is not None else None
        payment = PaymentService(db).refund_payment(request_data.payment_id, refund_amount, request_data.reason)
        return JSONResponse(status_code=200, content=payment.to_dict())
    except ValidationError as exc:
        return JSONResponse(status_code=400, content={"error": "VALIDATION_ERROR", "message": "Datos de entrada invalidos", "details": exc.errors(), "trace_id": _trace_id(request)})
    except ValueError as exc:
        is_not_found = "no encontrado" in str(exc).lower()
        return JSONResponse(status_code=404 if is_not_found else 400, content={"error": "NOT_FOUND" if is_not_found else "BUSINESS_ERROR", "message": str(exc), "trace_id": _trace_id(request)})
    except Exception as exc:
        logger.error("[%s] Error interno: %s", _trace_id(request), str(exc))
        return JSONResponse(status_code=500, content={"error": "INTERNAL_ERROR", "message": "Error procesando el reembolso", "trace_id": _trace_id(request)})


@router.post("/cancel")
async def cancel_payment(request: Request, db: Session = Depends(get_db), _user=Depends(require_auth)):
    try:
        parsed_data, json_error = await parse_json_body(request, required=True)
        if json_error:
            payload, status_code = json_error
            return JSONResponse(status_code=status_code, content=payload)
        request_data = PaymentCancelRequest(**(parsed_data or {}))
        payment = PaymentService(db).cancel_payment(request_data.payment_id, request_data.reason)
        return JSONResponse(status_code=200, content=payment.to_dict())
    except ValidationError as exc:
        return JSONResponse(status_code=400, content={"error": "VALIDATION_ERROR", "message": "Datos de entrada invalidos", "details": exc.errors(), "trace_id": _trace_id(request)})
    except ValueError as exc:
        is_not_found = "no encontrado" in str(exc).lower()
        return JSONResponse(status_code=404 if is_not_found else 400, content={"error": "NOT_FOUND" if is_not_found else "BUSINESS_ERROR", "message": str(exc), "trace_id": _trace_id(request)})
    except Exception as exc:
        logger.error("[%s] Error interno: %s", _trace_id(request), str(exc))
        return JSONResponse(status_code=500, content={"error": "INTERNAL_ERROR", "message": "Error cancelando el pago", "trace_id": _trace_id(request)})


@router.get("/{payment_id}")
async def get_payment(payment_id: str, request: Request, db: Session = Depends(get_db), _user=Depends(require_auth)):
    if not validate_uuid(payment_id):
        return JSONResponse(status_code=400, content={"error": "INVALID_UUID", "message": "ID de pago invalido", "trace_id": _trace_id(request)})
    try:
        payment = PaymentService(db).get_payment(payment_id)
        return JSONResponse(status_code=200, content=payment.to_dict())
    except ValueError as exc:
        return JSONResponse(status_code=404, content={"error": "NOT_FOUND", "message": str(exc), "trace_id": _trace_id(request)})
    except Exception as exc:
        logger.error("[%s] Error interno: %s", _trace_id(request), str(exc))
        return JSONResponse(status_code=500, content={"error": "INTERNAL_ERROR", "message": "Error obteniendo el pago", "trace_id": _trace_id(request)})


@router.get("/user/{user_id}")
async def get_user_payments(user_id: str, request: Request, db: Session = Depends(get_db), _user=Depends(require_auth)):
    limit, limit_error = parse_int_query_param(request.query_params.get("limit"), default=50, min_value=1, max_value=100)
    if limit_error:
        return JSONResponse(status_code=400, content={"error": "INVALID_PARAMETER", "message": limit_error, "trace_id": _trace_id(request)})
    offset, offset_error = parse_int_query_param(request.query_params.get("offset"), default=0, min_value=0)
    if offset_error:
        return JSONResponse(status_code=400, content={"error": "INVALID_PARAMETER", "message": offset_error, "trace_id": _trace_id(request)})
    try:
        payments = PaymentService(db).get_payments_by_user(user_id, int(limit or 50), int(offset or 0))
        return {"payments": [p.to_dict() for p in payments], "total": len(payments), "limit": int(limit or 50), "offset": int(offset or 0)}
    except Exception as exc:
        logger.error("[%s] Error interno: %s", _trace_id(request), str(exc))
        return JSONResponse(status_code=500, content={"error": "INTERNAL_ERROR", "message": "Error obteniendo pagos del usuario", "trace_id": _trace_id(request)})


@router.get("/order/{order_id}")
async def get_order_payments(order_id: str, request: Request, db: Session = Depends(get_db), _user=Depends(require_auth)):
    try:
        payments = PaymentService(db).get_payments_by_order(order_id)
        return {"payments": [p.to_dict() for p in payments], "total": len(payments)}
    except Exception as exc:
        logger.error("[%s] Error interno: %s", _trace_id(request), str(exc))
        return JSONResponse(status_code=500, content={"error": "INTERNAL_ERROR", "message": "Error obteniendo pagos de la orden", "trace_id": _trace_id(request)})
