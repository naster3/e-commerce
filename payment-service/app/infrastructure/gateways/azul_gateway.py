"""
Implementación del gateway de pago para Azul (República Dominicana).
Maneja toda la comunicación con la API de Azul.
"""
import hashlib
import hmac
import requests
import logging
from typing import Dict, Any, Optional
from datetime import datetime
from requests.adapters import HTTPAdapter
from ...config import settings
from ...utils.retry import RetryPolicy, retry_with_backoff
from .base_gateway import PaymentGateway, PaymentResult


logger = logging.getLogger(__name__)
RETRYABLE_STATUS_CODES = {429, 500, 502, 503, 504}


class AzulGateway(PaymentGateway):
    """
    Adaptador para procesar pagos con Azul (Banco Popular Dominicano).
    """
    
    def __init__(self, config: Dict[str, Any]):
        """
        Inicializa el gateway de Azul.
        
        Args:
            config: Debe incluir merchant_id, auth_key, api_url, etc.
        """
        super().__init__(config)
        self.merchant_id = config.get("merchant_id")
        self.merchant_name = config.get("merchant_name")
        self.merchant_type = config.get("merchant_type")
        self.currency_code = config.get("currency_code", "214")  # 214 = DOP
        self.auth_key = config.get("auth_key")
        api_url_raw = config.get("api_url")
        self.api_url: str = api_url_raw if isinstance(api_url_raw, str) else ""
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
        self.session = requests.Session()
        adapter = HTTPAdapter(
            pool_connections=max(1, int(settings.HTTP_POOL_CONNECTIONS)),
            pool_maxsize=max(1, int(settings.HTTP_POOL_MAXSIZE)),
            max_retries=0,
        )
        self.session.mount("http://", adapter)
        self.session.mount("https://", adapter)
        
        logger.info("Azul Gateway inicializado")

    @staticmethod
    def _is_retryable_exception(exc: Exception) -> bool:
        if isinstance(exc, (requests.Timeout, requests.ConnectionError)):
            return True
        if isinstance(exc, requests.HTTPError) and exc.response is not None:
            return exc.response.status_code in RETRYABLE_STATUS_CODES
        return False

    def _post_with_resilience(self, payload: Dict[str, Any]) -> requests.Response:
        def _call() -> requests.Response:
            response = self.session.post(
                self._require_api_url(),
                json=payload,
                headers={"Content-Type": "application/json"},
                timeout=self.timeout,
            )
            if response.status_code in RETRYABLE_STATUS_CODES:
                raise requests.HTTPError(
                    f"Retryable Azul status {response.status_code}",
                    response=response,
                )
            return response

        return retry_with_backoff(
            _call,
            policy=self.retry_policy,
            should_retry=self._is_retryable_exception,
        )
    
    def create_payment(
        self,
        amount: float,
        currency: str,
        payment_method_token: Optional[str] = None,
        customer_email: Optional[str] = None,
        description: Optional[str] = None,
        metadata: Optional[Dict[str, Any]] = None
    ) -> PaymentResult:
        """
        Crea una transacción en Azul.
        
        Nota: Azul requiere información de la tarjeta directamente.
        El token debe contener los datos de la tarjeta.
        """
        try:
            # Generar Order Number único
            order_number = self._generate_order_number()
            
            # Preparar el request
            request_data = {
                "Channel": "EC",
                "Store": self.merchant_id,
                "CardNumber": "",  # Debe venir del token
                "Expiration": "",  # Debe venir del token
                "CVC": "",  # Debe venir del token
                "PosInputMode": "E-Commerce",
                "TrxType": "Sale",
                "Amount": str(amount),
                "CurrencyPosCode": self.currency_code,
                "OrderNumber": order_number,
                "ECommerceUrl": metadata.get("return_url", "") if metadata else "",
                "CustomOrderId": metadata.get("custom_order_id", "") if metadata else ""
            }
            
            # En producción, el token debe ser procesado para extraer datos de tarjeta
            # Aquí es un ejemplo simplificado
            if payment_method_token:
                card_data = self._parse_card_token(payment_method_token)
                request_data.update(card_data)
            
            # Generar hash de autenticación
            auth_hash = self._generate_auth_hash(request_data)
            request_data["AuthHash"] = auth_hash
            
            # Realizar la llamada a Azul
            response = self._post_with_resilience(request_data)
            
            response_data = response.json()
            
            # Verificar respuesta
            approved = response_data.get("ResponseCode") == "ISO8583" and \
                      response_data.get("IsoCode") == "00"
            
            if approved:
                return PaymentResult(
                    success=True,
                    payment_id=response_data.get("AzulOrderId"),
                    transaction_id=response_data.get("RRN"),
                    status="APPROVED",
                    raw_response=response_data
                )
            else:
                return PaymentResult(
                    success=False,
                    status="DECLINED",
                    error_code=response_data.get("IsoCode"),
                    error_message=response_data.get("ResponseMessage"),
                    raw_response=response_data
                )
        
        except requests.RequestException as e:
            logger.error(f"Error de conexión con Azul: {str(e)}")
            return PaymentResult(
                success=False,
                status="ERROR",
                error_code="CONNECTION_ERROR",
                error_message=f"Error de conexión: {str(e)}"
            )
        
        except Exception as e:
            logger.error(f"Error inesperado en Azul create_payment: {str(e)}")
            return PaymentResult(
                success=False,
                status="ERROR",
                error_code="UNEXPECTED_ERROR",
                error_message=str(e)
            )
    
    def confirm_payment(
        self,
        payment_id: str,
        payment_method_token: Optional[str] = None
    ) -> PaymentResult:
        """
        En Azul, la confirmación se hace en create_payment.
        Este método consulta el estado.
        """
        return self.get_payment_status(payment_id)
    
    def cancel_payment(
        self,
        payment_id: str,
        reason: Optional[str] = None
    ) -> PaymentResult:
        """
        Cancela (void) una transacción en Azul.
        Solo disponible el mismo día de la transacción.
        """
        try:
            request_data = {
                "Channel": "EC",
                "Store": self.merchant_id,
                "TrxType": "Void",
                "AzulOrderId": payment_id
            }
            
            auth_hash = self._generate_auth_hash(request_data)
            request_data["AuthHash"] = auth_hash
            
            response = self._post_with_resilience(request_data)
            
            response_data = response.json()
            
            success = response_data.get("ResponseCode") == "ISO8583" and \
                     response_data.get("IsoCode") == "00"
            
            return PaymentResult(
                success=success,
                payment_id=payment_id,
                status="CANCELLED" if success else "ERROR",
                error_code=response_data.get("IsoCode") if not success else None,
                error_message=response_data.get("ResponseMessage") if not success else None,
                raw_response=response_data
            )
        
        except Exception as e:
            logger.error(f"Error al cancelar en Azul: {str(e)}")
            return PaymentResult(
                success=False,
                status="ERROR",
                error_code="CANCEL_ERROR",
                error_message=str(e)
            )
    
    def refund_payment(
        self,
        payment_id: str,
        amount: Optional[float] = None,
        reason: Optional[str] = None
    ) -> PaymentResult:
        """
        Reembolsa (refund) una transacción en Azul.
        """
        try:
            request_data = {
                "Channel": "EC",
                "Store": self.merchant_id,
                "TrxType": "Refund",
                "AzulOrderId": payment_id
            }
            
            if amount:
                request_data["Amount"] = str(amount)
            
            auth_hash = self._generate_auth_hash(request_data)
            request_data["AuthHash"] = auth_hash
            
            response = self._post_with_resilience(request_data)
            
            response_data = response.json()
            
            success = response_data.get("ResponseCode") == "ISO8583" and \
                     response_data.get("IsoCode") == "00"
            
            return PaymentResult(
                success=success,
                payment_id=payment_id,
                transaction_id=response_data.get("RRN"),
                status="REFUNDED" if success else "ERROR",
                error_code=response_data.get("IsoCode") if not success else None,
                error_message=response_data.get("ResponseMessage") if not success else None,
                raw_response=response_data
            )
        
        except Exception as e:
            logger.error(f"Error al reembolsar en Azul: {str(e)}")
            return PaymentResult(
                success=False,
                status="ERROR",
                error_code="REFUND_ERROR",
                error_message=str(e)
            )
    
    def get_payment_status(self, payment_id: str) -> PaymentResult:
        """
        Consulta el estado de una transacción en Azul.
        """
        try:
            request_data = {
                "Channel": "EC",
                "Store": self.merchant_id,
                "TrxType": "Query",
                "AzulOrderId": payment_id
            }
            
            auth_hash = self._generate_auth_hash(request_data)
            request_data["AuthHash"] = auth_hash
            
            response = self._post_with_resilience(request_data)
            
            response_data = response.json()
            
            status = self._map_azul_status(response_data)
            
            return PaymentResult(
                success=True,
                payment_id=payment_id,
                transaction_id=response_data.get("RRN"),
                status=status,
                raw_response=response_data
            )
        
        except Exception as e:
            logger.error(f"Error al consultar estado en Azul: {str(e)}")
            return PaymentResult(
                success=False,
                status="ERROR",
                error_code="QUERY_ERROR",
                error_message=str(e)
            )
    
    def verify_webhook_signature(
        self,
        payload: bytes,
        signature: str
    ) -> bool:
        """
        Verifica la firma de un webhook de Azul.
        Azul usa hash SHA-512.
        """
        try:
            if not self.auth_key:
                logger.error("AZUL_AUTH_KEY no configurada para validar webhooks")
                return False

            expected_hash = hashlib.sha512(
                (payload.decode() + self.auth_key).encode()
            ).hexdigest()

            return hmac.compare_digest(expected_hash.lower(), signature.lower())

        except Exception as e:
            logger.error(f"Error al verificar firma de webhook: {str(e)}")
            return False
    
    def _generate_order_number(self) -> str:
        """Genera un número de orden único."""
        timestamp = datetime.now().strftime("%Y%m%d%H%M%S")
        return f"ORD{timestamp}"
    
    def _generate_auth_hash(self, request_data: Dict[str, Any]) -> str:
        """
        Genera el hash de autenticación requerido por Azul.
        """
        if not self.auth_key:
            raise ValueError("AZUL auth_key no configurada")

        # Concatenar los campos en el orden específico de Azul
        data_to_hash = ""
        for key in sorted(request_data.keys()):
            if key != "AuthHash":
                data_to_hash += str(request_data[key])
        
        data_to_hash += self.auth_key
        
        return hashlib.sha512(data_to_hash.encode()).hexdigest()

    def _require_api_url(self) -> str:
        """Return configured API URL or raise."""
        api_url = self.api_url.strip()
        if not api_url:
            raise ValueError("AZUL api_url no configurada")
        return api_url
    
    def _parse_card_token(self, token: str) -> Dict[str, str]:
        """
        Parsea el token de tarjeta.
        En producción, esto debe ser más seguro y manejar tokens encriptados.
        """
        # Esto es un ejemplo simplificado
        # En producción, el token debe venir encriptado y procesarse de forma segura
        return {
            "CardNumber": "",
            "Expiration": "",
            "CVC": ""
        }
    
    def _map_azul_status(self, response_data: Dict[str, Any]) -> str:
        """
        Mapea el estado de Azul a nuestros estados internos.
        """
        response_code = response_data.get("ResponseCode")
        iso_code = response_data.get("IsoCode")
        
        if response_code == "ISO8583" and iso_code == "00":
            return "APPROVED"
        elif iso_code in ["05", "51", "54", "61"]:
            return "DECLINED"
        else:
            return "ERROR"
