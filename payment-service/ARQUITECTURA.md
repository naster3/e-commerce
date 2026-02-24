# Arquitectura del Payment Service

## 🏗️ Visión General

El Payment Service es un microservicio diseñado con arquitectura limpia y principios SOLID, permitiendo escalabilidad horizontal, mantenibilidad y fácil integración de nuevas pasarelas de pago.

## 📐 Capas de la Arquitectura

```
┌─────────────────────────────────────────────────────────────────┐
│                        PRESENTATION LAYER                        │
│                    (Routes / Controllers)                        │
│  - Recepción de requests HTTP                                   │
│  - Validación inicial con schemas Pydantic                      │
│  - Autenticación JWT / API Key                                  │
│  - Manejo de respuestas y errores                              │
└────────────────────────────┬────────────────────────────────────┘
                             │
                             ▼
┌─────────────────────────────────────────────────────────────────┐
│                         SERVICE LAYER                            │
│                      (Business Logic)                            │
│  - Orquestación de operaciones                                  │
│  - Validación con servicios externos                            │
│  - Gestión de transacciones                                     │
│  - Logging y métricas                                           │
└────────────────────────────┬────────────────────────────────────┘
                             │
                             ▼
┌─────────────────────────────────────────────────────────────────┐
│                        ADAPTER LAYER                             │
│                    (Gateway Pattern)                             │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐         │
│  │   Stripe     │  │     Azul     │  │   PayPal     │         │
│  │   Gateway    │  │   Gateway    │  │   Gateway    │         │
│  └──────────────┘  └──────────────┘  └──────────────┘         │
│  - Implementan interfaz común                                   │
│  - Patrón Strategy para intercambio                            │
│  - Mapeo de respuestas a formato interno                       │
└────────────────────────────┬────────────────────────────────────┘
                             │
                             ▼
┌─────────────────────────────────────────────────────────────────┐
│                      PERSISTENCE LAYER                           │
│                    (Models / Database)                           │
│  - SQLAlchemy ORM                                               │
│  - Gestión de transacciones                                     │
│  - Migraciones con Alembic                                      │
└─────────────────────────────────────────────────────────────────┘
```

## 🎯 Patrón Strategy - Gateways

### Base Gateway (Interfaz)

```python
class PaymentGateway(ABC):
    @abstractmethod
    def create_payment(self, ...): pass
    
    @abstractmethod
    def confirm_payment(self, ...): pass
    
    @abstractmethod
    def refund_payment(self, ...): pass
    
    @abstractmethod
    def cancel_payment(self, ...): pass
```

### Implementaciones

```
┌──────────────────────────────────────────────────────────────┐
│                    GatewayFactory                             │
│                                                               │
│  get_gateway("STRIPE")  →  StripeGateway                     │
│  get_gateway("AZUL")    →  AzulGateway                       │
│  get_gateway("PAYPAL")  →  PayPalGateway (futuro)            │
└──────────────────────────────────────────────────────────────┘
```

**Ventajas:**
- ✅ Agregar nuevas pasarelas sin modificar código existente
- ✅ Cambiar de pasarela de forma dinámica
- ✅ Testear cada gateway de forma independiente
- ✅ Mapeo consistente de respuestas

## 🔄 Flujo de Pago Completo

```
┌──────────┐
│ Frontend │
└────┬─────┘
     │ 1. POST /api/payments/create
     ▼
┌──────────────────┐
│  PaymentRoute   │  2. Validar request (Pydantic)
└────┬─────────────┘
     │ 3. Autenticar (JWT/API Key)
     ▼
┌──────────────────┐
│ PaymentService  │  4. Validar usuario (User Service)
└────┬─────────────┘  5. Validar orden (Order Service)
     │                6. Crear payment (PENDING)
     ▼
┌──────────────────┐
│ GatewayFactory  │  7. Obtener gateway apropiado
└────┬─────────────┘
     │
     ▼
┌──────────────────┐
│  StripeGateway  │  8. Llamar API Stripe
└────┬─────────────┘  9. Crear PaymentIntent
     │
     ▼
┌──────────────────┐
│ PaymentService  │  10. Actualizar status
└────┬─────────────┘  11. Crear evento
     │                12. Notificar (Notification Service)
     ▼
┌──────────────────┐
│  PaymentRoute   │  13. Retornar respuesta
└────┬─────────────┘
     │
     ▼
┌──────────┐
│ Frontend │  14. Mostrar resultado
└──────────┘
```

## 🔐 Seguridad en Capas

### 1. Autenticación y Autorización

```
Request → Middleware de Auth → Verificación → Handler
            │
            ├─ JWT Token: Usuarios finales
            ├─ API Key: Servicios internos
            └─ Webhook Signature: Pasarelas externas
```

### 2. Validación de Datos

```python
# Capa 1: Pydantic Schema
class PaymentCreateRequest(BaseModel):
    amount: Decimal = Field(gt=0, le=100000)
    currency: str = Field(pattern=r'^[A-Z]{3}$')
    # ...

# Capa 2: Business Validation
- Validar que usuario existe
- Validar que orden es válida
- Verificar monto coincide con orden

# Capa 3: Gateway Validation
- Validación específica de cada pasarela
- Rate limiting
- Fraud detection
```

### 3. Manejo de Secretos

```bash
# ❌ NUNCA en el código
stripe_key = "sk_live_abc123..."

# ✅ Variables de entorno
stripe_key = os.getenv("STRIPE_SECRET_KEY")

# ✅ Vault (producción)
stripe_key = vault.get_secret("stripe_secret_key")
```

## 📊 Estados de Pago

```
PENDING ─────┬──→ APPROVED ──→ REFUNDED
             │
             ├──→ DECLINED
             │
             ├──→ CANCELLED
             │
             └──→ ERROR
```

### Transiciones Válidas

| Desde | Hacia | Operación |
|-------|-------|-----------|
| PENDING | APPROVED | Confirmación exitosa |
| PENDING | DECLINED | Tarjeta rechazada |
| PENDING | ERROR | Error técnico |
| PENDING | CANCELLED | Cancelado por usuario |
| APPROVED | REFUNDED | Reembolso procesado |

## 🔄 Integración con Microservicios

### 1. User Service

```python
# Validar que el usuario existe y está activo
user = requests.get(
    f"{USER_SERVICE_URL}/api/users/{user_id}",
    headers={"X-API-Key": API_KEY}
)
```

### 2. Order Service

```python
# Validar orden y obtener detalles
order = requests.get(
    f"{ORDER_SERVICE_URL}/api/orders/{order_id}",
    headers={"X-API-Key": API_KEY}
)

# Actualizar estado después del pago
requests.patch(
    f"{ORDER_SERVICE_URL}/api/orders/{order_id}/status",
    json={"status": "PAID"},
    headers={"X-API-Key": API_KEY}
)
```

### 3. Notification Service

```python
# Enviar notificación de pago exitoso
requests.post(
    f"{NOTIFICATION_SERVICE_URL}/api/notifications/send",
    json={
        "type": "email",
        "to": customer_email,
        "template": "payment_confirmation",
        "data": payment_data
    },
    headers={"X-API-Key": API_KEY}
)
```

## 📈 Observabilidad

### 1. Logging Estructurado

```python
logger.info(
    "Payment created",
    extra={
        "trace_id": trace_id,
        "user_id": user_id,
        "amount": amount,
        "gateway": gateway,
        "status": status
    }
)
```

### 2. Métricas (Prometheus)

```python
# Contadores
payment_total.inc()
payment_approved_total.inc()
payment_declined_total.inc()

# Histogramas
payment_amount.observe(amount)
payment_duration.observe(duration)

# Gauges
active_payments.set(count)
```

### 3. Tracing

```python
# Cada request tiene un trace_id único
trace_id = f"PAY-{uuid.uuid4().hex[:16]}"

# Se propaga a todos los servicios
headers = {
    "X-Trace-Id": trace_id,
    "X-API-Key": API_KEY
}
```

## 🚀 Escalabilidad

### Horizontal Scaling

```
┌─────────────────────────────────────────────┐
│              Load Balancer                   │
└───┬────────────────────────────────────┬────┘
    │                                    │
    ▼                                    ▼
┌───────────────┐              ┌───────────────┐
│ Payment API 1 │              │ Payment API 2 │
└───────┬───────┘              └───────┬───────┘
        │                              │
        └──────────────┬───────────────┘
                       ▼
              ┌────────────────┐
              │   PostgreSQL   │
              │   (Primary)    │
              └────────┬───────┘
                       │
              ┌────────┴───────┐
              ▼                ▼
       ┌──────────┐    ┌──────────┐
       │ Replica1 │    │ Replica2 │
       └──────────┘    └──────────┘
```

### Características Stateless

- ✅ No sesiones en memoria
- ✅ Estado en base de datos
- ✅ Tokens JWT auto-contenidos
- ✅ Cache distribuido (Redis)

## 🧪 Testing Strategy

```
┌─────────────────────────────────────────────┐
│              Unit Tests                      │
│  - Services                                  │
│  - Adapters                                  │
│  - Validators                                │
└─────────────────────────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────┐
│          Integration Tests                   │
│  - API Endpoints                             │
│  - Database operations                       │
│  - Gateway mocks                             │
└─────────────────────────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────┐
│            E2E Tests                         │
│  - Flujo completo de pago                   │
│  - Webhooks                                  │
│  - Frontend integration                      │
└─────────────────────────────────────────────┘
```

## 📦 Deployment

### Docker

```dockerfile
# Multi-stage build para optimización
FROM python:3.11-slim AS builder
# ... build dependencies

FROM python:3.11-slim
# ... runtime only
```

### Kubernetes

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: payment-service
spec:
  replicas: 3
  selector:
    matchLabels:
      app: payment-service
  template:
    spec:
      containers:
      - name: payment-api
        image: payment-service:latest
        ports:
        - containerPort: 5000
        livenessProbe:
          httpGet:
            path: /health
            port: 5000
        readinessProbe:
          httpGet:
            path: /ready
            port: 5000
```

## 🔮 Extensiones Futuras

### 1. Nuevas Pasarelas

```python
# Agregar PayPal
class PayPalGateway(PaymentGateway):
    def create_payment(self, ...):
        # Implementación específica de PayPal
        pass
```

### 2. Event Sourcing

```
Payment Created → Payment Approved → Payment Refunded
    ↓                  ↓                   ↓
Event Store (todos los cambios de estado)
```

### 3. Webhooks Asíncronos

```
Webhook recibido → Cola RabbitMQ → Worker procesa
```

### 4. Caching

```python
@cache.memoize(timeout=300)
def get_payment(payment_id):
    return db.query(Payment).get(payment_id)
```

## 📚 Referencias

- [Stripe API Documentation](https://stripe.com/docs/api)
- [Azul API Documentation](https://www.azul.com.do/developers)
- [Clean Architecture](https://blog.cleancoder.com/uncle-bob/2012/08/13/the-clean-architecture.html)
- [Microservices Patterns](https://microservices.io/patterns/)
