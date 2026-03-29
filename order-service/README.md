# Order Service

Servicio de ordenes del monorepo e-commerce. Expone una API FastAPI para crear, consultar y operar ordenes bajo el prefijo `/api/v1/orders`.

## Estado actual

- Runtime principal: FastAPI
- Puerto standalone por defecto: `5002`
- Persistencia local por defecto: `order-service/orders_dev.db`
- Integracion en el gateway: `/orders`

## Estructura

```text
order-service/
├── app.py
├── fastapi_app.py
├── fastapi/
├── application/
├── domain/
├── infrastructure/
├── alembic/
├── docs/
├── postman/
├── tests/
├── config.py
├── seed.py
└── Dockerfile
```

## Endpoints principales

```text
GET    /api/v1/health
GET    /api/v1/orders
GET    /api/v1/orders/{order_id}
GET    /api/v1/orders/{order_id}/timeline
GET    /api/v1/orders/statuses
GET    /api/v1/orders/statuses/internal
POST   /api/v1/orders
POST   /api/v1/orders/{order_id}/pay
POST   /api/v1/orders/{order_id}/ship
POST   /api/v1/orders/{order_id}/cancel
```

## Ejecucion local

Este servicio usa el entorno compartido del repo en `/.venv` y el `requirements.txt` raiz.

```bash
cd order-service
..\\.venv\\Scripts\\python.exe app.py
```

API disponible en [http://127.0.0.1:5002](http://127.0.0.1:5002).

Variables utiles:

```dotenv
APP_ENV=development
APP_HOST=0.0.0.0
APP_PORT=5002
DATABASE_URL=sqlite:///order-service/orders_dev.db
JWT_SECRET=dev-secret-key-change-in-production
PAYMENT_PROVIDER=mock
SHIPPING_PROVIDER=mock
```

## Migraciones y seed

```bash
cd order-service
..\\.venv\\Scripts\\python.exe -m alembic upgrade head
..\\.venv\\Scripts\\python.exe seed.py
```

## Docker

El `Dockerfile` esta pensado para construirse desde la raiz del monorepo:

```bash
docker build -f order-service/Dockerfile -t order-service .
docker run --rm -p 5002:5002 order-service
```

## Tests

```bash
.\\.venv\\Scripts\\python.exe -m pytest order-service\\tests order-service\\..\\tests\\unit\\test_fastapi_orders_and_cart_apps.py -q
```

## Notas

- `app.py` es el entrypoint principal del servicio.
- `fastapi_app.py` se mantiene como alias de compatibilidad.
- El gateway del proyecto monta este servicio en `/orders`.
