"""HTTP integration client for user/order/notification services."""

from __future__ import annotations

import logging
from functools import lru_cache
from typing import Any, Dict, Optional

import requests
from requests.adapters import HTTPAdapter

from ...config import settings
from ...utils.retry import RetryPolicy, retry_with_backoff
from ...utils.auth import generate_jwt

logger = logging.getLogger(__name__)
RETRYABLE_STATUS_CODES = {429, 500, 502, 503, 504}


@lru_cache(maxsize=1)
def _shared_session() -> requests.Session:
    session = requests.Session()
    adapter = HTTPAdapter(
        pool_connections=max(1, int(settings.HTTP_POOL_CONNECTIONS)),
        pool_maxsize=max(1, int(settings.HTTP_POOL_MAXSIZE)),
        max_retries=0,
    )
    session.mount("http://", adapter)
    session.mount("https://", adapter)
    return session


class ExternalServices:
    """Client used by payment service to talk to other services."""

    def __init__(self):
        self.timeout = (
            float(settings.HTTP_CONNECT_TIMEOUT),
            float(settings.HTTP_READ_TIMEOUT),
        )
        self.retry_policy = RetryPolicy(
            attempts=max(1, int(settings.HTTP_RETRY_ATTEMPTS)),
            base_delay_seconds=max(0.0, float(settings.HTTP_RETRY_BASE_DELAY_SECONDS)),
            max_delay_seconds=max(0.0, float(settings.HTTP_RETRY_MAX_DELAY_SECONDS)),
            jitter=True,
        )
        self.session = _shared_session()
        self.user_service_url = settings.USER_SERVICE_URL.rstrip("/")
        self.order_service_url = settings.ORDER_SERVICE_URL.rstrip("/")
        self.notification_service_url = settings.NOTIFICATION_SERVICE_URL.rstrip("/")
        self.monolith_base_url = settings.MONOLITH_INTERNAL_BASE_URL.rstrip("/")

        self.user_validation_enabled = settings.USER_VALIDATION_ENABLED
        self.user_validate_path = settings.USER_VALIDATE_PATH
        self.order_validate_path = settings.ORDER_VALIDATE_PATH
        self.order_payment_update_path = settings.ORDER_PAYMENT_UPDATE_PATH
        self.notification_webhook_path = settings.NOTIFICATION_WEBHOOK_PATH
        self.notification_webhook_api_key = settings.NOTIFICATION_WEBHOOK_API_KEY or settings.API_KEY

        self.allow_external_mocks = settings.ALLOW_EXTERNAL_MOCKS
        self._order_is_monolith_loopback = self.order_service_url == f"{self.monolith_base_url}/orders"
        self._notification_is_monolith_loopback = (
            self.notification_service_url == f"{self.monolith_base_url}/notifications"
        )

    def _internal_headers(self, trace_id: str, *, for_webhook: bool = False) -> Dict[str, str]:
        headers = {
            "X-Trace-ID": trace_id,
            "Content-Type": "application/json",
        }

        if for_webhook:
            if self.notification_webhook_api_key:
                headers["X-API-Key"] = self.notification_webhook_api_key
        else:
            try:
                service_token = generate_jwt("payment-service", {"roles": ["service"]})
                headers["Authorization"] = f"Bearer {service_token}"
            except Exception as exc:
                logger.warning("[%s] No se pudo generar JWT de servicio: %s", trace_id, str(exc))

        return headers

    @staticmethod
    def _is_retryable_exception(exc: Exception) -> bool:
        if isinstance(exc, (requests.Timeout, requests.ConnectionError)):
            return True
        if isinstance(exc, requests.HTTPError) and exc.response is not None:
            return exc.response.status_code in RETRYABLE_STATUS_CODES
        return False

    def _request_with_resilience(
        self,
        *,
        method: str,
        url: str,
        trace_id: str,
        **kwargs: Any,
    ) -> requests.Response:
        def _do_request() -> requests.Response:
            response = self.session.request(method=method, url=url, timeout=self.timeout, **kwargs)
            if response.status_code in RETRYABLE_STATUS_CODES:
                raise requests.HTTPError(
                    f"Retryable upstream status {response.status_code} for {method} {url}",
                    response=response,
                )
            return response

        return retry_with_backoff(
            _do_request,
            policy=self.retry_policy,
            should_retry=self._is_retryable_exception,
        )

    def validate_user(self, user_id: str, trace_id: str) -> bool:
        """Validate user existence/status."""
        if not self.user_validation_enabled:
            logger.debug("[%s] User validation disabled, skipping", trace_id)
            return True

        if not self.user_validate_path:
            logger.warning("[%s] USER_VALIDATE_PATH not configured, skipping", trace_id)
            return True

        try:
            path = self.user_validate_path.format(user_id=user_id)
            url = f"{self.user_service_url}{path}"
            response = self._request_with_resilience(
                method="GET",
                url=url,
                trace_id=trace_id,
                headers=self._internal_headers(trace_id),
            )

            if response.status_code == 200:
                user_data = response.json()
                return bool(user_data.get("active", True))
            if response.status_code == 404:
                logger.warning("[%s] Usuario %s no encontrado", trace_id, user_id)
                return False

            logger.error("[%s] Error validando usuario: status %s", trace_id, response.status_code)
            return False

        except requests.RequestException as exc:
            logger.error("[%s] Error conectando con User Service: %s", trace_id, str(exc))
            if self.allow_external_mocks:
                logger.warning("[%s] ALLOW_EXTERNAL_MOCKS=true: omitiendo validacion usuario", trace_id)
                return True
            return False

    def validate_order(self, order_id: str, trace_id: str) -> Optional[Dict[str, Any]]:
        """Validate order and return its data."""
        # In monolith dev, avoid HTTP loopback calls to the same process.
        if self.allow_external_mocks and self._order_is_monolith_loopback:
            logger.warning(
                "[%s] Monolith loopback detectado, usando mock de orden para evitar timeout interno",
                trace_id,
            )
            return {
                "id": order_id,
                "amount": 99.99,
                "status": "PENDING_PAYMENT",
            }

        try:
            path = self.order_validate_path.format(order_id=order_id)
            url = f"{self.order_service_url}{path}"

            response = self._request_with_resilience(
                method="GET",
                url=url,
                trace_id=trace_id,
                headers=self._internal_headers(trace_id),
            )

            if response.status_code == 200:
                payload = response.json()
                if "amount" not in payload and "total" in payload:
                    payload["amount"] = payload["total"]
                return payload
            if response.status_code == 404:
                logger.warning("[%s] Orden %s no encontrada", trace_id, order_id)
                return None

            logger.error("[%s] Error validando orden: status %s", trace_id, response.status_code)
            return None

        except requests.RequestException as exc:
            logger.error("[%s] Error conectando con Order Service: %s", trace_id, str(exc))
            if self.allow_external_mocks:
                logger.warning("[%s] ALLOW_EXTERNAL_MOCKS=true: usando mock de orden", trace_id)
                return {
                    "id": order_id,
                    "amount": 99.99,
                    "status": "PENDING",
                }
            return None

    def update_order_payment_status(
        self,
        order_id: str,
        payment_id: str,
        payment_status: str,
        trace_id: str,
    ) -> bool:
        """Sync payment status to order service."""
        if self.allow_external_mocks and self._order_is_monolith_loopback:
            logger.warning(
                "[%s] Monolith loopback detectado, omitiendo sync de estado de orden",
                trace_id,
            )
            return True

        try:
            if payment_status != "APPROVED":
                return True

            path = self.order_payment_update_path.format(order_id=order_id)
            url = f"{self.order_service_url}{path}"
            idempotency_key = f"pay-sync:{payment_id}:{payment_status}"
            response = self._request_with_resilience(
                method="POST",
                url=url,
                trace_id=trace_id,
                headers={
                    **self._internal_headers(trace_id),
                    "Idempotency-Key": idempotency_key,
                },
            )
            return response.status_code in (200, 202, 409)

        except requests.RequestException as exc:
            logger.error("[%s] Error actualizando orden en Order Service: %s", trace_id, str(exc))
            return False

    def send_payment_notification(
        self,
        payment_id: str,
        user_id: str,
        order_id: str,
        status: str,
        amount: float,
        currency: str,
        customer_email: Optional[str] = None,
        error_message: Optional[str] = None,
        trace_id: str = "",
    ) -> bool:
        """Send payment event to notification service."""
        if self.allow_external_mocks and self._notification_is_monolith_loopback:
            logger.warning(
                "[%s] Monolith loopback detectado, omitiendo webhook de notificacion",
                trace_id,
            )
            return True

        try:
            url = f"{self.notification_service_url}{self.notification_webhook_path}"
            notification_type = self._get_notification_type(status)
            event_id = f"payment:{payment_id}:{status.lower()}"
            data = {
                "event_id": event_id,
                "event_name": notification_type,
                "source": "payments",
                "data": {
                    "payment_id": payment_id,
                    "user_id": user_id,
                    "order_id": order_id,
                    "status": status,
                    "amount": amount,
                    "currency": currency,
                    "email": customer_email,
                    "error_message": error_message,
                },
                "meta": {
                    "dedupe_key": event_id,
                    "channel_preferences": ["email"],
                },
            }

            response = self._request_with_resilience(
                method="POST",
                url=url,
                trace_id=trace_id,
                json=data,
                headers=self._internal_headers(trace_id, for_webhook=True),
            )

            if response.status_code in [200, 201, 202]:
                logger.info("[%s] Notificacion enviada exitosamente", trace_id)
                return True

            logger.warning("[%s] Error enviando notificacion: status %s", trace_id, response.status_code)
            return False

        except requests.RequestException as exc:
            logger.error("[%s] Error conectando con Notification Service: %s", trace_id, str(exc))
            return False

    def _get_notification_type(self, status: str) -> str:
        notification_types = {
            "APPROVED": "payment.approved",
            "DECLINED": "payment.declined",
            "ERROR": "payment.error",
            "REFUNDED": "payment.refunded",
            "CANCELLED": "payment.cancelled",
        }
        return notification_types.get(status, "payment.status_changed")
