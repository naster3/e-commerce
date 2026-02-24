"""Development mock gateway for local payment flows."""

from __future__ import annotations

import uuid
from typing import Any, Dict, Optional

from .base_gateway import PaymentGateway, PaymentResult


class MockGateway(PaymentGateway):
    """In-memory deterministic gateway used when real providers are unavailable."""

    def __init__(self, config: Dict[str, Any]):
        super().__init__(config)
        self.provider_name = str(config.get("provider_name", "MOCK")).upper()

    def create_payment(
        self,
        amount: float,
        currency: str,
        payment_method_token: Optional[str] = None,
        customer_email: Optional[str] = None,
        description: Optional[str] = None,
        metadata: Optional[Dict[str, Any]] = None,
    ) -> PaymentResult:
        token = (payment_method_token or "").strip().lower()
        if token in {"fail", "pm_fail", "decline"}:
            return PaymentResult(
                success=False,
                payment_id=f"mock_pi_{uuid.uuid4().hex[:12]}",
                transaction_id=f"mock_txn_{uuid.uuid4().hex[:12]}",
                status="DECLINED",
                error_code="MOCK_DECLINED",
                error_message="Pago rechazado por simulador",
                raw_response={"provider": self.provider_name, "mock": True},
            )

        payment_id = f"mock_pi_{uuid.uuid4().hex[:12]}"
        transaction_id = f"mock_txn_{uuid.uuid4().hex[:12]}"
        return PaymentResult(
            success=True,
            payment_id=payment_id,
            transaction_id=transaction_id,
            status="APPROVED",
            raw_response={
                "provider": self.provider_name,
                "mock": True,
                "amount": amount,
                "currency": currency.upper(),
                "customer_email": customer_email,
                "description": description,
                "metadata": metadata or {},
            },
        )

    def confirm_payment(
        self,
        payment_id: str,
        payment_method_token: Optional[str] = None,
    ) -> PaymentResult:
        return PaymentResult(
            success=True,
            payment_id=payment_id,
            transaction_id=f"mock_txn_{uuid.uuid4().hex[:12]}",
            status="APPROVED",
            raw_response={"provider": self.provider_name, "mock": True},
        )

    def cancel_payment(
        self,
        payment_id: str,
        reason: Optional[str] = None,
    ) -> PaymentResult:
        return PaymentResult(
            success=True,
            payment_id=payment_id,
            status="CANCELLED",
            raw_response={"provider": self.provider_name, "mock": True, "reason": reason},
        )

    def refund_payment(
        self,
        payment_id: str,
        amount: Optional[float] = None,
        reason: Optional[str] = None,
    ) -> PaymentResult:
        return PaymentResult(
            success=True,
            payment_id=payment_id,
            transaction_id=f"mock_ref_{uuid.uuid4().hex[:12]}",
            status="REFUNDED",
            raw_response={
                "provider": self.provider_name,
                "mock": True,
                "amount": amount,
                "reason": reason,
            },
        )

    def get_payment_status(self, payment_id: str) -> PaymentResult:
        return PaymentResult(
            success=True,
            payment_id=payment_id,
            status="APPROVED",
            raw_response={"provider": self.provider_name, "mock": True},
        )

    def verify_webhook_signature(
        self,
        payload: bytes,
        signature: str,
    ) -> bool:
        return bool(payload) or bool(signature)
