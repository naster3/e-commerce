# Payment Service - Backend

> Nota: este repo usa un unico entorno Python compartido en `/.venv` y un unico `requirements.txt` en la raiz.

Microservicio de pagos construido con Flask, diseÃ±ado para procesar pagos a travÃ©s de mÃºltiples pasarelas (Stripe y Azul).

## CaracterÃ­sticas

- âœ… Arquitectura en capas (Routes, Services, Adapters, Models)
- âœ… PatrÃ³n Strategy para mÃºltiples pasarelas de pago
- âœ… IntegraciÃ³n con Stripe y Azul Popular (RD)
- âœ… AutenticaciÃ³n JWT y API Keys
- âœ… ValidaciÃ³n robusta con Pydantic
- âœ… Logging estructurado
- âœ… Health checks y mÃ©tricas
- âœ… Webhooks seguros
- âœ… Base de datos PostgreSQL con SQLAlchemy
- âœ… Dockerizado y listo para producciÃ³n

## Estructura del Proyecto

```text
payment-service/
  app/
    api/routes/                # Entrypoints modulares de endpoints
    application/services/      # Entrypoints modulares de casos de uso
    infrastructure/gateways/   # Entrypoints modulares de pasarelas
    domain/                    # Entrypoints modulares de modelos/schemas
    core/                      # Entrypoints modulares de config base
    routes/                    # Compatibilidad legacy (sin romper imports)
    services/                  # Compatibilidad legacy (sin romper imports)
    adapters/                  # Compatibilidad legacy (sin romper imports)
    models/
    schemas/
    utils/
    app.py
  tests/
  migrations/
```

## InstalaciÃ³n

### Desarrollo Local

1. Crear entorno virtual:
```bash
python -m venv .venv
source .venv/bin/activate  # Linux/Mac
# o
.venv\Scripts\activate  # Windows
```

2. Instalar dependencias:
```bash
pip install -r requirements.txt
```

3. Configurar variables de entorno:
```bash
cp .env.example .env
# Editar .env con tus credenciales
```

4. Iniciar base de datos:
```bash
docker-compose up postgres -d
```

5. Ejecutar aplicaciÃ³n:
```bash
python -m app.app
```

### Con Docker

```bash
# Desde la raÃ­z del proyecto
docker-compose up payment-service
```

## API Endpoints

### Pagos

- `POST /api/payments/create` - Crear nuevo pago
- `POST /api/payments/confirm` - Confirmar pago
- `POST /api/payments/refund` - Reembolsar pago
- `POST /api/payments/cancel` - Cancelar pago
- `GET /api/payments/{id}` - Obtener pago por ID
- `GET /api/payments/user/{user_id}` - Listar pagos de usuario
- `GET /api/payments/order/{order_id}` - Listar pagos de orden

### Webhooks

- `POST /webhooks/stripe` - Webhook de Stripe
- `POST /webhooks/azul` - Webhook de Azul

### Health & Monitoring

- `GET /health` - Health check
- `GET /ready` - Readiness check
- `GET /metrics` - MÃ©tricas Prometheus

## Ejemplo de Uso

### Crear un Pago

```bash
curl -X POST http://localhost:5000/api/payments/create \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer YOUR_JWT_TOKEN" \
  -d '{
    "user_id": "user_123",
    "order_id": "order_456",
    "amount": 99.99,
    "currency": "USD",
    "gateway": "STRIPE",
    "customer_email": "cliente@example.com",
    "payment_method_token": "pm_card_visa"
  }'
```

### Respuesta

```json
{
  "id": "550e8400-e29b-41d4-a716-446655440000",
  "trace_id": "PAY-ABC123",
  "status": "APPROVED",
  "amount": 99.99,
  "currency": "USD",
  "gateway": "STRIPE",
  "created_at": "2024-01-15T10:30:00Z"
}
```

## ConfiguraciÃ³n de Pasarelas

### Stripe

1. Obtener claves desde: https://dashboard.stripe.com/apikeys
2. Configurar en `.env`:
```
STRIPE_SECRET_KEY=sk_test_...
STRIPE_PUBLISHABLE_KEY=pk_test_...
STRIPE_WEBHOOK_SECRET=whsec_...
```

### Azul (RepÃºblica Dominicana)

1. Contactar a Azul para obtener credenciales
2. Configurar en `.env`:
```
AZUL_MERCHANT_ID=your_id
AZUL_AUTH_KEY=your_key
```

## Testing

```bash
# Ejecutar todos los tests
pytest

# Con coverage
pytest --cov=app --cov-report=html

# Tests especÃ­ficos
pytest tests/unit/
pytest tests/integration/
```

## Seguridad

- âœ… Nunca exponer claves privadas en el cÃ³digo
- âœ… Usar variables de entorno para credenciales
- âœ… Validar firmas de webhooks
- âœ… Implementar rate limiting en producciÃ³n
- âœ… Usar HTTPS en producciÃ³n
- âœ… Sanitizar inputs del usuario

## Monitoreo

El servicio expone mÃ©tricas en `/metrics` compatibles con Prometheus:
- Total de pagos
- Pagos aprobados
- Pagos pendientes
- Pagos rechazados

## Troubleshooting

### Error de conexiÃ³n a base de datos
```bash
# Verificar que PostgreSQL estÃ© corriendo
docker-compose ps postgres

# Ver logs
docker-compose logs postgres
```

### Gateway no disponible
```bash
# Verificar configuraciÃ³n en .env
# Verificar logs del servicio
docker-compose logs payment-service
```

## Licencia

MIT


