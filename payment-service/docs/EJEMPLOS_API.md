# Ejemplos de API

Todos los ejemplos asumen ejecución local directa del servicio en `http://localhost:5000`. Si usas el compose standalone de `payment-service`, cambia a `http://localhost:5002`. Si usas el gateway del monorepo, antepone `/payments`.

## Headers comunes

```http
Content-Type: application/json
Authorization: Bearer <jwt>
Idempotency-Key: unique-key-123
```

## Crear pago

```bash
curl -X POST http://localhost:5000/api/payments/create ^
  -H "Content-Type: application/json" ^
  -H "Authorization: Bearer <jwt>" ^
  -H "Idempotency-Key: payment-create-001" ^
  -d "{\"user_id\":\"user_123\",\"order_id\":\"order_456\",\"amount\":99.99,\"currency\":\"USD\",\"gateway\":\"STRIPE\",\"customer_email\":\"cliente@example.com\",\"customer_name\":\"Juan Perez\",\"description\":\"Pago de orden 456\",\"payment_method_token\":\"pm_card_visa\"}"
```

## Confirmar pago

```bash
curl -X POST http://localhost:5000/api/payments/confirm ^
  -H "Content-Type: application/json" ^
  -H "Authorization: Bearer <jwt>" ^
  -H "Idempotency-Key: payment-confirm-001" ^
  -d "{\"payment_id\":\"550e8400-e29b-41d4-a716-446655440000\",\"payment_method_token\":\"pm_card_visa\"}"
```

## Reembolsar pago

```bash
curl -X POST http://localhost:5000/api/payments/refund ^
  -H "Content-Type: application/json" ^
  -H "Authorization: Bearer <jwt>" ^
  -d "{\"payment_id\":\"550e8400-e29b-41d4-a716-446655440000\",\"amount\":50.00,\"reason\":\"requested_by_customer\"}"
```

## Cancelar pago

```bash
curl -X POST http://localhost:5000/api/payments/cancel ^
  -H "Content-Type: application/json" ^
  -H "Authorization: Bearer <jwt>" ^
  -d "{\"payment_id\":\"550e8400-e29b-41d4-a716-446655440000\",\"reason\":\"cancelled_by_user\"}"
```

## Obtener pago

```bash
curl -X GET http://localhost:5000/api/payments/550e8400-e29b-41d4-a716-446655440000 ^
  -H "Authorization: Bearer <jwt>"
```

## Listar pagos de usuario

```bash
curl -X GET "http://localhost:5000/api/payments/user/user_123?limit=20&offset=0" ^
  -H "Authorization: Bearer <jwt>"
```

## Listar pagos de una orden

```bash
curl -X GET http://localhost:5000/api/payments/order/order_456 ^
  -H "Authorization: Bearer <jwt>"
```

## Health, ready y metrics

```bash
curl http://localhost:5000/health
curl http://localhost:5000/ready
curl http://localhost:5000/metrics
```

## Webhook Stripe

```bash
curl -X POST http://localhost:5000/webhooks/stripe ^
  -H "Content-Type: application/json" ^
  -H "Stripe-Signature: <signature>" ^
  -d "{\"id\":\"evt_123\",\"type\":\"payment_intent.succeeded\",\"data\":{\"object\":{\"id\":\"pi_123\"}}}"
```

## Webhook Azul

```bash
curl -X POST http://localhost:5000/webhooks/azul ^
  -H "Content-Type: application/json" ^
  -H "X-Azul-Signature: <signature>" ^
  -d "{\"EventId\":\"evt_azul_123\",\"EventType\":\"approved\",\"AzulOrderId\":\"pay_123\",\"IsoCode\":\"00\"}"
```

## Ejemplo Python

```python
import requests

BASE_URL = "http://localhost:5000"
HEADERS = {
    "Authorization": "Bearer <jwt>",
    "Content-Type": "application/json",
    "Idempotency-Key": "payment-create-001",
}

payload = {
    "user_id": "user_123",
    "order_id": "order_456",
    "amount": 99.99,
    "currency": "USD",
    "gateway": "STRIPE",
    "customer_email": "cliente@example.com",
    "customer_name": "Juan Perez",
    "description": "Pago de orden 456",
    "payment_method_token": "pm_card_visa",
}

response = requests.post(f"{BASE_URL}/api/payments/create", json=payload, headers=HEADERS, timeout=30)
print(response.status_code)
print(response.json())
```

## Notas

- `create` y `confirm` usan control de idempotencia.
- Los endpoints protegidos requieren auth.
- Los webhooks validan firma y deduplican eventos.
