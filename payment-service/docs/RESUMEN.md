# Resumen

`payment-service` es el servicio de pagos del monorepo `e-commerce`.

## Estado actual

- Runtime HTTP nativo en FastAPI.
- Entrypoint principal en `payment-service/app/fastapi/`.
- Entrypoints vigentes en `payment-service/entrypoint.py` y `payment-service/app/app.py`.
- Tooling standalone conservado en `docker-compose.yml`, `Dockerfile` y `start.sh`.

## Que hace

- Crea pagos.
- Confirma pagos pendientes.
- Reembolsa pagos.
- Cancela pagos.
- Expone webhooks para Stripe y Azul.
- Publica `health`, `ready` y `metrics`.

## Endpoints clave

```text
POST /api/payments/create
POST /api/payments/confirm
POST /api/payments/refund
POST /api/payments/cancel
GET  /api/payments/{payment_id}
GET  /api/payments/user/{user_id}
GET  /api/payments/order/{order_id}
POST /webhooks/stripe
POST /webhooks/azul
GET  /health
GET  /ready
GET  /metrics
```

## Estructura actual

```text
payment-service/
|-- entrypoint.py           # entrypoint publico del servicio
|-- app/fastapi/            # app factory, dependencies y routers
|-- app/application/services/ # logica de negocio
|-- app/infrastructure/gateways/ # gateways de pago
|-- app/models/             # modelos ORM
|-- app/schemas/            # schemas HTTP
|-- app/utils/              # db, auth, logging, runtime
|-- docs/                   # documentacion auxiliar
|-- postman/                # colecciones y ambientes
|-- tests/                  # pruebas del servicio
|-- Dockerfile
|-- docker-compose.yml
|-- run.py
`-- start.sh
```

## Operacion

- Directo: `python payment-service\run.py`
- Standalone Docker: `cd payment-service && docker compose up --build -d`
- Via gateway: prefijo `/payments`

## Validacion recomendada

```bash
.\.venv\Scripts\python.exe -m pytest tests\unit\test_fastapi_payment_app.py payment-service\tests\test_hardening.py -q
```
