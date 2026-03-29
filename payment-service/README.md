# Payment Service

Servicio de pagos del monorepo `e-commerce`. Corre sobre FastAPI/ASGI y centraliza creacion, confirmacion, reembolso y webhooks de pagos.

> Nota: el proyecto usa un solo entorno Python compartido en `/.venv` y un solo `requirements.txt` en la raiz.

## Resumen

- Servicio HTTP de pagos con soporte para Stripe y Azul.
- Runtime nativo en `payment-service/app/fastapi/`.
- Persistencia con SQLAlchemy.
- Health, readiness y metricas incluidas.
- Se monta en el gateway principal bajo `/payments`.

## Rutas en el monolito

Cuando el gateway principal esta levantado, este servicio queda expuesto en:

- Base del servicio: `http://127.0.0.1:5000/payments`
- Health: `http://127.0.0.1:5000/payments/health`
- Ready: `http://127.0.0.1:5000/payments/ready`
- Metrics: `http://127.0.0.1:5000/payments/metrics`
- Docs: `http://127.0.0.1:5000/payments/docs`

Si ejecutas solo este servicio, por defecto escucha en `http://127.0.0.1:5000`. El compose standalone de este directorio lo publica en `http://127.0.0.1:5002`.

## Stack

- FastAPI
- Uvicorn / Gunicorn
- SQLAlchemy
- Pydantic
- Stripe
- Azul
- pytest

## Estructura

```text
payment-service/
|-- app/
|   |-- fastapi/                  # App FastAPI nativa, lifecycle y routers
|   |-- adapters/                 # Integraciones de gateways
|   |-- application/             # Capa de aplicacion
|   |-- config/                  # Settings centralizados
|   |-- core/                    # Wrappers de compatibilidad
|   |-- domain/                  # Modelos y schemas de dominio
|   |-- infrastructure/          # Gateways e integraciones
|   |-- models/                  # Modelos ORM
|   |-- schemas/                 # Schemas HTTP
|   |-- services/                # Servicios de negocio
|   |-- utils/                   # DB, auth, logging, runtime
|   `-- app.py                   # Entrypoint ASGI de compatibilidad
|-- docs/                        # Guias y ejemplos
|-- migrations/                  # SQL de migraciones
|-- postman/                     # Colecciones y ambientes
|-- tests/                       # Tests del servicio
|-- Dockerfile
|-- docker-compose.yml
|-- fastapi_app.py               # Alias de compatibilidad
|-- run.py
`-- start.sh
```

## Endpoints principales

```text
POST /api/payments/create
POST /api/payments/confirm
POST /api/payments/refund
POST /api/payments/{payment_id}/cancel
GET  /api/payments/{payment_id}
GET  /api/payments/user/{user_id}
GET  /health
GET  /ready
GET  /metrics
POST /webhooks/stripe
POST /webhooks/azul
```

## Como ejecutarlo

### Opcion 1: levantar todo el proyecto

Desde la raiz del repo:

```bash
pnpm run dev:all
```

### Opcion 2: levantar solo el monolito FastAPI

Desde la raiz del repo:

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python monolith_fastapi\run.py
```

### Opcion 3: levantar solo este servicio

Desde la raiz del repo:

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python payment-service\run.py
```

## Variables de entorno relevantes

```dotenv
ENVIRONMENT=development
DEBUG=false
PORT=5000
DATABASE_URL=sqlite:///payment-service/payment_service_dev.db
SECRET_KEY=change-this-in-production
JWT_SECRET_KEY=change-this-jwt-secret
API_KEY=
ENFORCE_IDEMPOTENCY=true
MONOLITH_INTERNAL_BASE_URL=http://localhost:5000
STRIPE_SECRET_KEY=
STRIPE_PUBLISHABLE_KEY=
STRIPE_WEBHOOK_SECRET=
AZUL_MERCHANT_ID=
AZUL_AUTH_KEY=
CORS_ORIGINS=http://localhost:5173,http://127.0.0.1:5173
```

Notas:

- En desarrollo el servicio puede usar SQLite local por defecto.
- En produccion conviene usar `DATABASE_URL` apuntando a PostgreSQL.
- El compose standalone fija `PORT=5002` para evitar choque con el gateway principal.

## Docker standalone

Este directorio mantiene un compose local solo para `payment-service` + PostgreSQL:

```bash
cd payment-service
docker compose up --build -d
```

URLs esperadas:

- API: `http://localhost:5002`
- Health: `http://localhost:5002/health`
- Metrics: `http://localhost:5002/metrics`

## Ejemplo rapido

```bash
curl -X POST http://localhost:5000/api/payments/create ^
  -H "Content-Type: application/json" ^
  -H "Authorization: Bearer YOUR_JWT_TOKEN" ^
  -d "{\"user_id\":\"user_123\",\"order_id\":\"order_456\",\"amount\":99.99,\"currency\":\"USD\",\"gateway\":\"STRIPE\",\"customer_email\":\"cliente@example.com\",\"payment_method_token\":\"pm_card_visa\"}"
```

## Testing

Desde la raiz del repo:

```bash
.\.venv\Scripts\python.exe -m pytest tests\unit\test_fastapi_payment_app.py payment-service\tests\test_hardening.py -q
```

## Estado

Servicio migrado a FastAPI con routers nativos en `app/fastapi`. La mayor deuda restante esta en docs auxiliares y tooling standalone historico, no en el runtime principal.
