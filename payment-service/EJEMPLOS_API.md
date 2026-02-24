# 🧪 Ejemplos de Uso - Payment Service API

Esta guía contiene ejemplos prácticos de cómo usar la API del Payment Service en diferentes lenguajes y escenarios.

## 📋 Tabla de Contenidos

1. [Configuración Inicial](#configuración-inicial)
2. [Crear un Pago](#crear-un-pago)
3. [Confirmar un Pago](#confirmar-un-pago)
4. [Obtener Estado de Pago](#obtener-estado-de-pago)
5. [Reembolsar un Pago](#reembolsar-un-pago)
6. [Historial de Pagos](#historial-de-pagos)
7. [Webhooks](#webhooks)
8. [Manejo de Errores](#manejo-de-errores)

---

## 🔧 Configuración Inicial

### Variables de Entorno

```bash
export API_URL="http://localhost:5000"
export API_KEY="mi-api-key-789"
export STRIPE_PUBLISHABLE_KEY="pk_test_..."
```

### Headers Comunes

Todos los requests requieren estos headers:

```http
Content-Type: application/json
X-API-Key: tu-api-key
```

Para autenticación con JWT:

```http
Authorization: Bearer eyJhbGciOiJIUzI1NiIs...
```

---

## 💳 Crear un Pago

### Con Stripe

#### cURL

```bash
curl -X POST http://localhost:5000/api/payments/create \
  -H "Content-Type: application/json" \
  -H "X-API-Key: mi-api-key-789" \
  -d '{
    "user_id": "user_12345",
    "order_id": "order_67890",
    "amount": 149.99,
    "currency": "USD",
    "gateway": "STRIPE",
    "customer_email": "cliente@example.com",
    "customer_name": "Juan Pérez",
    "description": "Compra de producto Premium",
    "payment_method_token": "pm_1234567890",
    "metadata": {
      "product_id": "prod_abc",
      "campaign": "black_friday"
    }
  }'
```

#### Python

```python
import requests

def crear_pago_stripe(
    user_id: str,
    order_id: str,
    amount: float,
    payment_method_token: str,
    customer_email: str
):
    """
    Crea un pago con Stripe.
    """
    url = "http://localhost:5000/api/payments/create"
    headers = {
        "Content-Type": "application/json",
        "X-API-Key": "mi-api-key-789"
    }
    
    payload = {
        "user_id": user_id,
        "order_id": order_id,
        "amount": amount,
        "currency": "USD",
        "gateway": "STRIPE",
        "customer_email": customer_email,
        "customer_name": "Cliente Test",
        "description": f"Pago de orden {order_id}",
        "payment_method_token": payment_method_token,
        "metadata": {
            "source": "api_python"
        }
    }
    
    response = requests.post(url, json=payload, headers=headers)
    
    if response.status_code == 201:
        payment = response.json()
        print(f"✅ Pago creado: {payment['id']}")
        print(f"   Estado: {payment['status']}")
        print(f"   Monto: ${payment['amount']}")
        return payment
    else:
        print(f"❌ Error: {response.json()}")
        return None

# Uso
payment = crear_pago_stripe(
    user_id="user_123",
    order_id="order_456",
    amount=99.99,
    payment_method_token="pm_card_visa",
    customer_email="test@example.com"
)
```

#### JavaScript/Node.js

```javascript
const axios = require('axios');

async function crearPagoStripe({
  userId,
  orderId,
  amount,
  paymentMethodToken,
  customerEmail
}) {
  try {
    const response = await axios.post(
      'http://localhost:5000/api/payments/create',
      {
        user_id: userId,
        order_id: orderId,
        amount: amount,
        currency: 'USD',
        gateway: 'STRIPE',
        customer_email: customerEmail,
        customer_name: 'Cliente Test',
        description: `Pago de orden ${orderId}`,
        payment_method_token: paymentMethodToken,
        metadata: {
          source: 'api_nodejs'
        }
      },
      {
        headers: {
          'Content-Type': 'application/json',
          'X-API-Key': 'mi-api-key-789'
        }
      }
    );

    console.log('✅ Pago creado:', response.data.id);
    console.log('   Estado:', response.data.status);
    console.log('   Monto:', response.data.amount);
    
    return response.data;
  } catch (error) {
    console.error('❌ Error:', error.response?.data || error.message);
    return null;
  }
}

// Uso
crearPagoStripe({
  userId: 'user_123',
  orderId: 'order_456',
  amount: 99.99,
  paymentMethodToken: 'pm_card_visa',
  customerEmail: 'test@example.com'
});
```

#### PHP

```php
<?php

function crearPagoStripe(
    $userId,
    $orderId,
    $amount,
    $paymentMethodToken,
    $customerEmail
) {
    $url = 'http://localhost:5000/api/payments/create';
    
    $data = [
        'user_id' => $userId,
        'order_id' => $orderId,
        'amount' => $amount,
        'currency' => 'USD',
        'gateway' => 'STRIPE',
        'customer_email' => $customerEmail,
        'customer_name' => 'Cliente Test',
        'description' => "Pago de orden {$orderId}",
        'payment_method_token' => $paymentMethodToken,
        'metadata' => [
            'source' => 'api_php'
        ]
    ];
    
    $ch = curl_init($url);
    curl_setopt($ch, CURLOPT_POST, 1);
    curl_setopt($ch, CURLOPT_POSTFIELDS, json_encode($data));
    curl_setopt($ch, CURLOPT_RETURNTRANSFER, true);
    curl_setopt($ch, CURLOPT_HTTPHEADER, [
        'Content-Type: application/json',
        'X-API-Key: mi-api-key-789'
    ]);
    
    $response = curl_exec($ch);
    $httpCode = curl_getinfo($ch, CURLINFO_HTTP_CODE);
    curl_close($ch);
    
    if ($httpCode === 201) {
        $payment = json_decode($response, true);
        echo "✅ Pago creado: {$payment['id']}\n";
        echo "   Estado: {$payment['status']}\n";
        echo "   Monto: \${$payment['amount']}\n";
        return $payment;
    } else {
        echo "❌ Error: {$response}\n";
        return null;
    }
}

// Uso
$payment = crearPagoStripe(
    'user_123',
    'order_456',
    99.99,
    'pm_card_visa',
    'test@example.com'
);
?>
```

### Con Azul (República Dominicana)

```bash
curl -X POST http://localhost:5000/api/payments/create \
  -H "Content-Type: application/json" \
  -H "X-API-Key: mi-api-key-789" \
  -d '{
    "user_id": "user_12345",
    "order_id": "order_67890",
    "amount": 5000.00,
    "currency": "DOP",
    "gateway": "AZUL",
    "customer_email": "cliente@example.com.do",
    "customer_name": "María González",
    "description": "Compra en tienda online",
    "payment_method_token": "card_token_aqui",
    "metadata": {
      "store_id": "store_rd_01"
    }
  }'
```

---

## ✅ Confirmar un Pago

Usado cuando el pago requiere autenticación adicional (3D Secure).

```bash
curl -X POST http://localhost:5000/api/payments/confirm \
  -H "Content-Type: application/json" \
  -H "X-API-Key: mi-api-key-789" \
  -d '{
    "payment_id": "pay_abc123",
    "payment_method_token": "pm_confirmed_token"
  }'
```

```python
def confirmar_pago(payment_id: str, token: str):
    url = "http://localhost:5000/api/payments/confirm"
    headers = {
        "Content-Type": "application/json",
        "X-API-Key": "mi-api-key-789"
    }
    
    payload = {
        "payment_id": payment_id,
        "payment_method_token": token
    }
    
    response = requests.post(url, json=payload, headers=headers)
    return response.json()
```

---

## 🔍 Obtener Estado de Pago

### Por ID

```bash
curl -X GET http://localhost:5000/api/payments/pay_abc123 \
  -H "X-API-Key: mi-api-key-789"
```

```python
def obtener_pago(payment_id: str):
    url = f"http://localhost:5000/api/payments/{payment_id}"
    headers = {"X-API-Key": "mi-api-key-789"}
    
    response = requests.get(url, headers=headers)
    
    if response.status_code == 200:
        payment = response.json()
        print(f"Pago: {payment['id']}")
        print(f"Estado: {payment['status']}")
        print(f"Monto: ${payment['amount']} {payment['currency']}")
        print(f"Gateway: {payment['gateway']}")
        return payment
    else:
        print(f"Error: {response.json()}")
        return None
```

### Por Trace ID

```bash
curl -X GET "http://localhost:5000/api/payments?trace_id=PAY-ABC123" \
  -H "X-API-Key: mi-api-key-789"
```

---

## 💰 Reembolsar un Pago

### Reembolso Total

```bash
curl -X POST http://localhost:5000/api/payments/refund \
  -H "Content-Type: application/json" \
  -H "X-API-Key: mi-api-key-789" \
  -d '{
    "payment_id": "pay_abc123",
    "reason": "requested_by_customer"
  }'
```

```python
def reembolsar_pago(payment_id: str, reason: str):
    """
    Reembolsa un pago completamente.
    """
    url = "http://localhost:5000/api/payments/refund"
    headers = {
        "Content-Type": "application/json",
        "X-API-Key": "mi-api-key-789"
    }
    
    payload = {
        "payment_id": payment_id,
        "reason": reason
    }
    
    response = requests.post(url, json=payload, headers=headers)
    
    if response.status_code == 200:
        result = response.json()
        print(f"✅ Reembolso exitoso")
        print(f"   Payment ID: {result['id']}")
        print(f"   Monto reembolsado: ${result['refunded_amount']}")
        return result
    else:
        print(f"❌ Error: {response.json()}")
        return None
```

### Reembolso Parcial

```bash
curl -X POST http://localhost:5000/api/payments/refund \
  -H "Content-Type: application/json" \
  -H "X-API-Key: mi-api-key-789" \
  -d '{
    "payment_id": "pay_abc123",
    "amount": 50.00,
    "reason": "partial_refund"
  }'
```

---

## 📜 Historial de Pagos

### Pagos de un Usuario

```bash
curl -X GET "http://localhost:5000/api/payments/user/user_123" \
  -H "X-API-Key: mi-api-key-789"
```

```python
def obtener_historial_usuario(user_id: str, limit: int = 10):
    url = f"http://localhost:5000/api/payments/user/{user_id}"
    headers = {"X-API-Key": "mi-api-key-789"}
    params = {"limit": limit}
    
    response = requests.get(url, headers=headers, params=params)
    
    if response.status_code == 200:
        payments = response.json()
        print(f"Pagos del usuario {user_id}:")
        for payment in payments:
            print(f"  - {payment['id']}: ${payment['amount']} ({payment['status']})")
        return payments
    else:
        print(f"Error: {response.json()}")
        return []
```

### Filtrar por Estado

```bash
curl -X GET "http://localhost:5000/api/payments?status=APPROVED&limit=20" \
  -H "X-API-Key: mi-api-key-789"
```

### Filtrar por Fecha

```bash
curl -X GET "http://localhost:5000/api/payments?start_date=2024-01-01&end_date=2024-01-31" \
  -H "X-API-Key: mi-api-key-789"
```

---

## 🔔 Webhooks

### Stripe Webhook

```python
from flask import Flask, request
import hmac
import hashlib

app = Flask(__name__)

@app.route('/webhooks/stripe', methods=['POST'])
def stripe_webhook():
    payload = request.data
    sig_header = request.headers.get('Stripe-Signature')
    webhook_secret = 'whsec_tu_webhook_secret'
    
    try:
        # Verificar firma
        event = verify_stripe_webhook(payload, sig_header, webhook_secret)
        
        # Manejar evento
        if event['type'] == 'payment_intent.succeeded':
            payment_intent = event['data']['object']
            print(f"✅ Pago exitoso: {payment_intent['id']}")
            # Actualizar orden, enviar email, etc.
            
        elif event['type'] == 'payment_intent.payment_failed':
            payment_intent = event['data']['object']
            print(f"❌ Pago fallido: {payment_intent['id']}")
            # Notificar al usuario
            
        return {'status': 'success'}, 200
        
    except Exception as e:
        print(f"Error procesando webhook: {e}")
        return {'error': str(e)}, 400

def verify_stripe_webhook(payload, sig_header, secret):
    """Verifica la firma del webhook de Stripe"""
    # Implementación de verificación
    pass
```

### Azul Webhook

```python
@app.route('/webhooks/azul', methods=['POST'])
def azul_webhook():
    data = request.json
    
    # Verificar autenticidad
    if not verify_azul_signature(data):
        return {'error': 'Invalid signature'}, 401
    
    # Procesar según tipo de evento
    if data.get('ResponseCode') == '00':
        # Pago aprobado
        order_id = data.get('OrderNumber')
        print(f"✅ Pago Azul aprobado: {order_id}")
    else:
        # Pago rechazado
        print(f"❌ Pago Azul rechazado")
    
    return {'status': 'received'}, 200
```

---

## ❌ Manejo de Errores

### Códigos de Error Comunes

| Código | Descripción | Acción |
|--------|-------------|--------|
| 400 | Bad Request | Verificar datos enviados |
| 401 | Unauthorized | Verificar API Key/JWT |
| 404 | Not Found | Payment ID inválido |
| 422 | Validation Error | Revisar schema de datos |
| 500 | Server Error | Contactar soporte |

### Ejemplo de Manejo de Errores

```python
def crear_pago_con_manejo_errores(payment_data: dict):
    try:
        response = requests.post(
            'http://localhost:5000/api/payments/create',
            json=payment_data,
            headers={'X-API-Key': 'mi-api-key-789'}
        )
        
        response.raise_for_status()
        
        return {
            'success': True,
            'payment': response.json()
        }
        
    except requests.exceptions.HTTPError as e:
        error_data = e.response.json()
        
        if e.response.status_code == 400:
            return {
                'success': False,
                'error': 'Datos inválidos',
                'details': error_data
            }
        elif e.response.status_code == 401:
            return {
                'success': False,
                'error': 'No autorizado - verificar API Key'
            }
        elif e.response.status_code == 422:
            return {
                'success': False,
                'error': 'Error de validación',
                'fields': error_data.get('errors', [])
            }
        else:
            return {
                'success': False,
                'error': 'Error del servidor',
                'details': error_data
            }
            
    except requests.exceptions.Timeout:
        return {
            'success': False,
            'error': 'Timeout - el servidor no respondió a tiempo'
        }
        
    except requests.exceptions.ConnectionError:
        return {
            'success': False,
            'error': 'Error de conexión - verificar que el servicio esté corriendo'
        }
```

---

## 🧪 Testing

### Test con Tarjetas de Prueba (Stripe)

```python
# Tarjeta exitosa
payment = crear_pago_stripe(
    user_id="test_user",
    order_id="test_order_1",
    amount=100.00,
    payment_method_token="pm_card_visa",  # 4242 4242 4242 4242
    customer_email="test@example.com"
)
assert payment['status'] == 'APPROVED'

# Tarjeta rechazada
payment = crear_pago_stripe(
    user_id="test_user",
    order_id="test_order_2",
    amount=100.00,
    payment_method_token="pm_card_visa_chargeDeclined",  # 4000 0000 0000 0002
    customer_email="test@example.com"
)
assert payment['status'] == 'DECLINED'
```

### Test End-to-End

```python
def test_flujo_completo_pago():
    """Test completo desde creación hasta reembolso"""
    
    # 1. Crear pago
    print("1. Creando pago...")
    payment = crear_pago_stripe(
        user_id="test_user",
        order_id="test_order",
        amount=99.99,
        payment_method_token="pm_card_visa",
        customer_email="test@example.com"
    )
    assert payment is not None
    assert payment['status'] == 'APPROVED'
    payment_id = payment['id']
    
    # 2. Verificar estado
    print("2. Verificando estado...")
    payment = obtener_pago(payment_id)
    assert payment['status'] == 'APPROVED'
    
    # 3. Reembolsar
    print("3. Reembolsando...")
    refund = reembolsar_pago(payment_id, "test_refund")
    assert refund is not None
    assert refund['status'] == 'REFUNDED'
    
    print("✅ Test completo exitoso")

# Ejecutar test
test_flujo_completo_pago()
```

---

## 📚 Recursos Adicionales

- [Documentación de Stripe](https://stripe.com/docs/api)
- [Documentación de Azul](https://www.azul.com.do/developers)
- [Postman Collection](./postman_collection.json)
- [OpenAPI Spec](./openapi.yaml)

---

**Nota:** Todos los ejemplos usan el ambiente de desarrollo (`localhost:5000`). En producción, reemplaza con tu URL real y usa variables de entorno para las claves.
