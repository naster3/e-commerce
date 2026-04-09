"""Endpoints de escritura para pagos."""

from __future__ import annotations

import logging
from typing import Any

from fastapi import APIRouter, Depends, Request
from fastapi.encoders import jsonable_encoder
from pydantic import ValidationError
from sqlalchemy.orm import Session

from ...schemas import PaymentCancelRequest, PaymentConfirmRequest, PaymentCreateRequest, PaymentRefundRequest
from ..dependencies import (
    enforce_idempotency,
    get_db,
    maybe_store_idempotency,
    parse_json_body,
    request_hash,
    require_auth,
)
from shared.http import internal_error_response, json_response, validation_error_response, value_error_response


logger = logging.getLogger(__name__)


def register_payment_write_routes(router: APIRouter, *, trace_id_getter, payment_service_factory) -> None:
    @router.post("/create")
    async def create_payment(request: Request, db: Session = Depends(get_db), _user=Depends(require_auth)):
        raw_data: dict[str, Any] = {}
        try:
            parsed_data, json_error = await parse_json_body(request, required=True)
            if json_error:
                payload, status_code = json_error
                return json_response(payload, status_code)
            raw_data = parsed_data or {}
            idempotency_key, req_hash, cached = enforce_idempotency(db, request=request, payload=raw_data)
            if cached:
                payload, status_code = cached
                return json_response(payload, status_code)
            request_data = PaymentCreateRequest(**raw_data)
            payment = payment_service_factory(db).create_payment(request_data, trace_id_getter(request))
            response_payload = payment.to_dict()
            maybe_store_idempotency(db, request=request, idempotency_key=idempotency_key, req_hash=req_hash, payload=response_payload, status_code=201)
            return json_response(response_payload, 201)
        except ValidationError as exc:
            payload = {"error": "VALIDATION_ERROR", "message": "Datos de entrada invalidos", "details": jsonable_encoder(exc.errors()), "trace_id": trace_id_getter(request)}
            maybe_store_idempotency(db, request=request, idempotency_key=request.headers.get("Idempotency-Key"), req_hash=request_hash(raw_data) if raw_data else None, payload=payload, status_code=400)
            return validation_error_response(exc, trace_id=trace_id_getter(request))
        except ValueError as exc:
            payload = {"error": "BUSINESS_ERROR", "message": str(exc), "trace_id": trace_id_getter(request)}
            maybe_store_idempotency(db, request=request, idempotency_key=request.headers.get("Idempotency-Key"), req_hash=request_hash(raw_data) if raw_data else None, payload=payload, status_code=400)
            return value_error_response(exc, trace_id=trace_id_getter(request), error="BUSINESS_ERROR")
        except Exception as exc:
            logger.error("[%s] Error interno: %s", trace_id_getter(request), str(exc))
            return internal_error_response(trace_id=trace_id_getter(request), message="Error procesando el pago")

    @router.post("/confirm")
    async def confirm_payment(request: Request, db: Session = Depends(get_db), _user=Depends(require_auth)):
        raw_data: dict[str, Any] = {}
        try:
            parsed_data, json_error = await parse_json_body(request, required=True)
            if json_error:
                payload, status_code = json_error
                return json_response(payload, status_code)
            raw_data = parsed_data or {}
            idempotency_key, req_hash, cached = enforce_idempotency(db, request=request, payload=raw_data)
            if cached:
                payload, status_code = cached
                return json_response(payload, status_code)
            request_data = PaymentConfirmRequest(**raw_data)
            payment = payment_service_factory(db).confirm_payment(request_data.payment_id, request_data.payment_method_token)
            response_payload = payment.to_dict()
            maybe_store_idempotency(db, request=request, idempotency_key=idempotency_key, req_hash=req_hash, payload=response_payload, status_code=200)
            return json_response(response_payload, 200)
        except ValidationError as exc:
            payload = {"error": "VALIDATION_ERROR", "message": "Datos de entrada invalidos", "details": jsonable_encoder(exc.errors()), "trace_id": trace_id_getter(request)}
            maybe_store_idempotency(
                db,
                request=request,
                idempotency_key=request.headers.get("Idempotency-Key"),
                req_hash=request_hash(raw_data) if raw_data else None,
                payload=payload,
                status_code=400,
            )
            return validation_error_response(exc, trace_id=trace_id_getter(request))
        except ValueError as exc:
            is_not_found = "no encontrado" in str(exc).lower()
            payload = {"error": "NOT_FOUND" if is_not_found else "BUSINESS_ERROR", "message": str(exc), "trace_id": trace_id_getter(request)}
            status_code = 404 if is_not_found else 400
            maybe_store_idempotency(
                db,
                request=request,
                idempotency_key=request.headers.get("Idempotency-Key"),
                req_hash=request_hash(raw_data) if raw_data else None,
                payload=payload,
                status_code=status_code,
            )
            return value_error_response(
                exc,
                trace_id=trace_id_getter(request),
                error="NOT_FOUND" if is_not_found else "BUSINESS_ERROR",
                status_code=status_code,
            )
        except Exception as exc:
            logger.error("[%s] Error interno: %s", trace_id_getter(request), str(exc))
            return internal_error_response(trace_id=trace_id_getter(request), message="Error confirmando el pago")

    @router.post("/refund")
    async def refund_payment(request: Request, db: Session = Depends(get_db), _user=Depends(require_auth)):
        raw_data: dict[str, Any] = {}
        try:
            parsed_data, json_error = await parse_json_body(request, required=True)
            if json_error:
                payload, status_code = json_error
                return json_response(payload, status_code)
            raw_data = parsed_data or {}
            idempotency_key, req_hash, cached = enforce_idempotency(db, request=request, payload=raw_data)
            if cached:
                payload, status_code = cached
                return json_response(payload, status_code)
            request_data = PaymentRefundRequest(**raw_data)
            refund_amount = float(request_data.amount) if request_data.amount is not None else None
            payment = payment_service_factory(db).refund_payment(request_data.payment_id, refund_amount, request_data.reason)
            response_payload = payment.to_dict()
            maybe_store_idempotency(
                db,
                request=request,
                idempotency_key=idempotency_key,
                req_hash=req_hash,
                payload=response_payload,
                status_code=200,
            )
            return json_response(response_payload, 200)
        except ValidationError as exc:
            payload = {"error": "VALIDATION_ERROR", "message": "Datos de entrada invalidos", "details": jsonable_encoder(exc.errors()), "trace_id": trace_id_getter(request)}
            maybe_store_idempotency(
                db,
                request=request,
                idempotency_key=request.headers.get("Idempotency-Key"),
                req_hash=request_hash(raw_data) if raw_data else None,
                payload=payload,
                status_code=400,
            )
            return validation_error_response(exc, trace_id=trace_id_getter(request))
        except ValueError as exc:
            is_not_found = "no encontrado" in str(exc).lower()
            payload = {"error": "NOT_FOUND" if is_not_found else "BUSINESS_ERROR", "message": str(exc), "trace_id": trace_id_getter(request)}
            status_code = 404 if is_not_found else 400
            maybe_store_idempotency(
                db,
                request=request,
                idempotency_key=request.headers.get("Idempotency-Key"),
                req_hash=request_hash(raw_data) if raw_data else None,
                payload=payload,
                status_code=status_code,
            )
            return value_error_response(
                exc,
                trace_id=trace_id_getter(request),
                error="NOT_FOUND" if is_not_found else "BUSINESS_ERROR",
                status_code=status_code,
            )
        except Exception as exc:
            logger.error("[%s] Error interno: %s", trace_id_getter(request), str(exc))
            return internal_error_response(trace_id=trace_id_getter(request), message="Error procesando el reembolso")

    @router.post("/cancel")
    async def cancel_payment(request: Request, db: Session = Depends(get_db), _user=Depends(require_auth)):
        raw_data: dict[str, Any] = {}
        try:
            parsed_data, json_error = await parse_json_body(request, required=True)
            if json_error:
                payload, status_code = json_error
                return json_response(payload, status_code)
            raw_data = parsed_data or {}
            idempotency_key, req_hash, cached = enforce_idempotency(db, request=request, payload=raw_data)
            if cached:
                payload, status_code = cached
                return json_response(payload, status_code)
            request_data = PaymentCancelRequest(**raw_data)
            payment = payment_service_factory(db).cancel_payment(request_data.payment_id, request_data.reason)
            response_payload = payment.to_dict()
            maybe_store_idempotency(
                db,
                request=request,
                idempotency_key=idempotency_key,
                req_hash=req_hash,
                payload=response_payload,
                status_code=200,
            )
            return json_response(response_payload, 200)
        except ValidationError as exc:
            payload = {"error": "VALIDATION_ERROR", "message": "Datos de entrada invalidos", "details": jsonable_encoder(exc.errors()), "trace_id": trace_id_getter(request)}
            maybe_store_idempotency(
                db,
                request=request,
                idempotency_key=request.headers.get("Idempotency-Key"),
                req_hash=request_hash(raw_data) if raw_data else None,
                payload=payload,
                status_code=400,
            )
            return validation_error_response(exc, trace_id=trace_id_getter(request))
        except ValueError as exc:
            is_not_found = "no encontrado" in str(exc).lower()
            payload = {"error": "NOT_FOUND" if is_not_found else "BUSINESS_ERROR", "message": str(exc), "trace_id": trace_id_getter(request)}
            status_code = 404 if is_not_found else 400
            maybe_store_idempotency(
                db,
                request=request,
                idempotency_key=request.headers.get("Idempotency-Key"),
                req_hash=request_hash(raw_data) if raw_data else None,
                payload=payload,
                status_code=status_code,
            )
            return value_error_response(
                exc,
                trace_id=trace_id_getter(request),
                error="NOT_FOUND" if is_not_found else "BUSINESS_ERROR",
                status_code=status_code,
            )
        except Exception as exc:
            logger.error("[%s] Error interno: %s", trace_id_getter(request), str(exc))
            return internal_error_response(trace_id=trace_id_getter(request), message="Error cancelando el pago")
