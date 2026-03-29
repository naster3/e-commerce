# Notification Service

Servicio de notificaciones del monorepo e-commerce. Expone una API FastAPI para webhooks, consulta de notificaciones, reintentos y health checks.

## Estado actual

- Runtime principal: FastAPI
- Puerto standalone por defecto: `8000`
- Persistencia local por defecto: `notification-service/notifications_dev.db`
- Integracion en el gateway: `/notifications`

## Estructura

```text
notification-service/
├── app.py
├── fastapi_app.py
├── fastapi/
├── application/
├── config/
├── domain/
├── infrastructure/
├── migrations/
├── schemas/
├── templates/
├── tests/
├── docker-compose.yml
├── Dockerfile
├── Makefile
└── notification_service_container.py
```

## Endpoints principales

```text
GET    /api/v1/health
GET    /api/v1/metrics
GET    /api/v1/notifications
GET    /api/v1/notifications/{id}
POST   /api/v1/notifications/{id}/retry
POST   /api/v1/notify/test
POST   /api/v1/webhooks/{source}
```

## Ejecucion local

Este servicio usa el entorno compartido del repo en `/.venv` y el `requirements.txt` raiz.

```bash
cd notification-service
..\.venv\Scripts\python.exe app.py
```

API disponible en [http://127.0.0.1:8000](http://127.0.0.1:8000).

Variables utiles:

```dotenv
APP_ENV=development
APP_HOST=0.0.0.0
APP_PORT=8000
DB_URL=sqlite:///notification-service/notifications_dev.db
REDIS_URL=redis://localhost:6379/0
RABBITMQ_URL=amqp://guest:guest@localhost:5672/
JWT_SECRET_KEY=dev-secret-key-change-me
ALLOWED_WEBHOOK_KEYS=order-service:xyz123,payment-service:abc456
```

## Docker standalone

El compose del servicio levanta solo lo necesario para esta API:

```bash
cd notification-service
docker compose up --build -d
```

Servicios:

- API: [http://127.0.0.1:8000](http://127.0.0.1:8000)
- PostgreSQL: `localhost:5432`
- Redis: `localhost:6379`
- RabbitMQ: `localhost:5672`
- RabbitMQ Management: [http://127.0.0.1:15672](http://127.0.0.1:15672)

## Tests

```bash
.\.venv\Scripts\python.exe -m pytest notification-service\tests\unit\test_notification_service_flow.py -q
```

## Notas

- `app.py` es el entrypoint principal del servicio.
- `fastapi_app.py` se mantiene como alias de compatibilidad.
- `notification_service_container.py` centraliza el wiring de repositorios y servicios.
- El servicio soporta Redis y RabbitMQ, pero en desarrollo puede ejecutarse sin ambos si la ruta que pruebas no los necesita.
