"""Webhook routes for native FastAPI payment service."""

from __future__ import annotations

import hashlib
import json
import logging
from datetime import UTC, datetime
from json import JSONDecodeError
from typing import Any

from fastapi import APIRouter, Request
from fastapi.responses import JSONResponse
from sqlalchemy.exc import IntegrityError

from ...infrastructure.gateways import GatewayFactory
from ...models import IdempotencyKey, Payment, PaymentStatus
from ..dependencies import get_db


logger = logging.getLogger(__name__)
router = APIRouter(prefix="/webhooks", tags=["payment-webhooks"])


def _hash_payload(payload: bytes) -> str:
    return hashlib.sha256(payload).hexdigest()


def _parse_event_data(payload: bytes) -> tuple[dict[str, Any], JSONResponse | None]:
    try:
        parsed_payload = json.loads(payload)
    except (JSONDecodeError, UnicodeDecodeError):
        return {}, JSONResponse(status_code=400, content={"error": "Invalid JSON payload"})
    if not isinstance(parsed_payload, dict):
        return {}, None
    return parsed_payload, None


def _normalize_event_id(value: Any) -> str | None:
    if value is None:
        return None
    text_value = str(value).strip()
    return text_value or None


def _extract_stripe_event_id(event_data: dict[str, Any]) -> str | None:
    direct = _normalize_event_id(event_data.get("id"))
    if direct:
        return direct
    event_type = _normalize_event_id(event_data.get("type")) or "unknown"
    payment_intent_id = _normalize_event_id(event_data.get("data", {}).get("object", {}).get("id"))
    if payment_intent_id:
        return f"{event_type}:{payment_intent_id}"
    return None


def _extract_azul_event_id(event_data: dict[str, Any]) -> str | None:
    direct = (
        _normalize_event_id(event_data.get("event_id"))
        or _normalize_event_id(event_data.get("EventId"))
        or _normalize_event_id(event_data.get("TransactionId"))
        or _normalize_event_id(event_data.get("RRN"))
    )
    if direct:
        return direct
    event_type = _normalize_event_id(event_data.get("EventType")) or "azul"
    payment_id = (
        _normalize_event_id(event_data.get("AzulOrderId"))
        or _normalize_event_id(event_data.get("azul_order_id"))
        or _normalize_event_id(event_data.get("payment_id"))
    )
    if payment_id:
        return f"{event_type}:{payment_id}"
    return None


def _find_duplicate(db, *, provider: str, event_id: str, request_path: str, payload_hash: str):
    dedupe_key = f"webhook:{provider}:{event_id}"
    existing = (
        db.query(IdempotencyKey)
        .filter(IdempotencyKey.idempotency_key == dedupe_key)
        .filter(IdempotencyKey.method == "POST")
        .filter(IdempotencyKey.path == request_path)
        .first()
    )
    if existing is None:
        return False, None
    if str(existing.request_hash) != payload_hash:
        return False, ({"error": "EVENT_ID_CONFLICT", "message": "El event_id ya fue usado con un payload diferente"}, 409)
    return True, None


def _store_dedupe(db, *, provider: str, event_id: str, request_path: str, payload_hash: str):
    record = IdempotencyKey(
        idempotency_key=f"webhook:{provider}:{event_id}",
        method="POST",
        path=request_path,
        request_hash=payload_hash,
        response_status=200,
        response_body={"status": "success", "provider": provider},
    )
    db.add(record)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()


def _handle_stripe_payment_succeeded(db, event_data: dict) -> None:
    payment_intent = event_data.get("data", {}).get("object", {})
    gateway_payment_id = payment_intent.get("id")
    if not gateway_payment_id:
        return
    payment = db.query(Payment).filter(Payment.gateway_payment_id == gateway_payment_id).first()
    if payment is not None:
        payment.status = PaymentStatus.APPROVED
        payment.processed_at = datetime.now(UTC)
        db.commit()


def _handle_stripe_payment_failed(db, event_data: dict) -> None:
    payment_intent = event_data.get("data", {}).get("object", {})
    gateway_payment_id = payment_intent.get("id")
    if not gateway_payment_id:
        return
    payment = db.query(Payment).filter(Payment.gateway_payment_id == gateway_payment_id).first()
    if payment is not None:
        payment.status = PaymentStatus.DECLINED
        last_error = payment_intent.get("last_payment_error", {})
        payment.error_code = last_error.get("code")
        payment.error_message = last_error.get("message")
        db.commit()


def _handle_stripe_charge_refunded(db, event_data: dict) -> None:
    charge = event_data.get("data", {}).get("object", {})
    payment_intent_id = charge.get("payment_intent")
    if not payment_intent_id:
        return
    payment = db.query(Payment).filter(Payment.gateway_payment_id == payment_intent_id).first()
    if payment is not None:
        payment.status = PaymentStatus.REFUNDED
        payment.refunded_at = datetime.now(UTC)
        db.commit()


def _handle_azul_webhook(db, event_data: dict) -> None:
    gateway_payment_id = (
        event_data.get("AzulOrderId")
        or event_data.get("azul_order_id")
        or event_data.get("payment_id")
        or event_data.get("data", {}).get("AzulOrderId")
    )
    if not gateway_payment_id:
        return

    payment = db.query(Payment).filter(Payment.gateway_payment_id == gateway_payment_id).first()
    if payment is None:
        return

    event_type = (event_data.get("EventType") or event_data.get("event_type") or "").lower()
    iso_code = str(event_data.get("IsoCode") or event_data.get("iso_code") or "").strip()
    next_status = None
    if "refund" in event_type:
        next_status = PaymentStatus.REFUNDED
        payment.refunded_at = datetime.now(UTC)
    elif "void" in event_type or "cancel" in event_type:
        next_status = PaymentStatus.CANCELLED
    elif iso_code == "00" or "approved" in event_type:
        next_status = PaymentStatus.APPROVED
        payment.processed_at = datetime.now(UTC)
    elif iso_code:
        next_status = PaymentStatus.DECLINED

    if next_status is not None:
        payment.status = next_status
        payment.error_code = None if next_status == PaymentStatus.APPROVED else (iso_code or payment.error_code)
        payment.error_message = None if next_status == PaymentStatus.APPROVED else event_data.get("ResponseMessage")
        db.commit()


@router.post("/stripe")
async def stripe_webhook(request: Request):
    db = next(get_db())
    try:
        payload = await request.body()
        payload_hash = _hash_payload(payload)
        signature = request.headers.get("Stripe-Signature")
        if not signature:
            return JSONResponse(status_code=400, content={"error": "Missing signature"})

        gateway = GatewayFactory.get_gateway("STRIPE")
        if not gateway:
            return JSONResponse(status_code=500, content={"error": "Gateway not configured"})
        if not gateway.verify_webhook_signature(payload, signature):
            return JSONResponse(status_code=400, content={"error": "Invalid signature"})

        event_data, parse_error = _parse_event_data(payload)
        if parse_error is not None:
            return parse_error
        event_id = _extract_stripe_event_id(event_data)
        if event_id:
            is_duplicate, conflict = _find_duplicate(db, provider="stripe", event_id=event_id, request_path=request.url.path, payload_hash=payload_hash)
            if conflict:
                payload_out, status_code = conflict
                return JSONResponse(status_code=status_code, content=payload_out)
            if is_duplicate:
                return JSONResponse(status_code=200, content={"status": "duplicate", "event_id": event_id})

        event_type = event_data.get("type")
        if event_type == "payment_intent.succeeded":
            _handle_stripe_payment_succeeded(db, event_data)
        elif event_type == "payment_intent.payment_failed":
            _handle_stripe_payment_failed(db, event_data)
        elif event_type == "charge.refunded":
            _handle_stripe_charge_refunded(db, event_data)

        if event_id:
            _store_dedupe(db, provider="stripe", event_id=event_id, request_path=request.url.path, payload_hash=payload_hash)
        return JSONResponse(status_code=200, content={"status": "success"})
    except Exception as exc:
        logger.error("Error procesando webhook de Stripe: %s", str(exc))
        return JSONResponse(status_code=500, content={"error": "Internal error"})
    finally:
        db.close()


@router.post("/azul")
async def azul_webhook(request: Request):
    db = next(get_db())
    try:
        payload = await request.body()
        payload_hash = _hash_payload(payload)
        signature = request.headers.get("X-Azul-Signature")
        if not signature:
            return JSONResponse(status_code=400, content={"error": "Missing signature"})

        gateway = GatewayFactory.get_gateway("AZUL")
        if not gateway:
            return JSONResponse(status_code=500, content={"error": "Gateway not configured"})
        if not gateway.verify_webhook_signature(payload, signature):
            return JSONResponse(status_code=400, content={"error": "Invalid signature"})

        event_data, parse_error = _parse_event_data(payload)
        if parse_error is not None:
            return parse_error
        event_id = _extract_azul_event_id(event_data)
        if event_id:
            is_duplicate, conflict = _find_duplicate(db, provider="azul", event_id=event_id, request_path=request.url.path, payload_hash=payload_hash)
            if conflict:
                payload_out, status_code = conflict
                return JSONResponse(status_code=status_code, content=payload_out)
            if is_duplicate:
                return JSONResponse(status_code=200, content={"status": "duplicate", "event_id": event_id})

        _handle_azul_webhook(db, event_data)
        if event_id:
            _store_dedupe(db, provider="azul", event_id=event_id, request_path=request.url.path, payload_hash=payload_hash)
        return JSONResponse(status_code=200, content={"status": "success"})
    except Exception as exc:
        logger.error("Error procesando webhook de Azul: %s", str(exc))
        return JSONResponse(status_code=500, content={"error": "Internal error"})
    finally:
        db.close()
