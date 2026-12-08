# E-commerce con React y FastAPI

Tienda full stack: el usuario consulta el catálogo, añade productos al carrito y confirma su pedido. El frontend usa React y el backend expone una API REST con Python y FastAPI.

**[Probar Naster Shoes Demo](https://naster-shoes-demo.vercel.app/):** prototipo interactivo de portafolio con catálogo de muestra, carrito y confirmación de pedido simulada. Está separado del backend real y no procesa pagos ni pide datos personales.

## Mi aporte

Integré el frontend con la API REST para conectar el catálogo, el carrito y la creación de pedidos. El catálogo usa Sanity; FastAPI reúne las rutas de autenticación, catálogo, carrito y órdenes en un solo punto de entrada.

## Flujo de compra

1. **Catálogo:** el usuario consulta productos.
2. **Carrito:** el usuario agrega productos y ajusta las cantidades.
3. **Pedido:** el backend procesa la compra y contempla casos como stock insuficiente.

El repositorio incluye [pruebas de extremo a extremo](tests/e2e/test_monolith_modular_runtime.py) para el flujo de compra y el caso de stock insuficiente. Para probarlo localmente, consulta [Desarrollo rápido](#desarrollo-rapido) o [Docker local](#docker-local).

## Stack

- `web/`: React + Vite + Tailwind
- `sanity/`: Sanity Studio
- `monolith_fastapi/`: gateway FastAPI/ASGI principal
- Servicios backend:
  - `login_jwt/`
  - `sanity_services/`
  - `carrito/`
  - `order-service/`
  - `notification-service/`
  - `payment-service/`
- `shared/`: utilidades comunes
- `requirements.txt`: dependencias Python unificadas
- `/.venv`: entorno Python compartido

## Desarrollo rapido

### Levantar frontend + Sanity + gateway

```bash
pnpm run dev:all
```

Ese supervisor levanta servidores de desarrollo reales:

- `web` con Vite en `5173`
- `sanity` en modo Studio en `3333`
- gateway FastAPI en `5000`

No requiere builds previos de `web/dist` ni `sanity/dist`, pero si requiere `pnpm` disponible en `PATH`.

URLs esperadas:

- Frontend: [http://localhost:5173](http://localhost:5173)
- Sanity Studio: [http://localhost:3333](http://localhost:3333)
- Gateway FastAPI: [http://localhost:5000](http://localhost:5000)

Para reiniciar:

```bash
pnpm run dev:all:restart
```

Para detener:

```bash
pnpm run dev:all:stop
```

### Levantar solo el gateway FastAPI

```bash
.\.venv\Scripts\python.exe monolith_fastapi\run.py
```

Por defecto escucha en [http://localhost:5000](http://localhost:5000). Si necesitas otro puerto:

```bash
set MONOLITH_PORT=8001
.\.venv\Scripts\python.exe monolith_fastapi\run.py
```

### Frontend por separado

```bash
pnpm --dir .\web dev
```

### Sanity por separado

```bash
pnpm --dir .\sanity dev
```

## Variables de entorno importantes

### Frontend

```dotenv
VITE_MONOLITH_URL=http://127.0.0.1:5000
VITE_SANITY_PROJECT_ID=your_project_id
VITE_SANITY_DATASET=production
VITE_SANITY_API_VERSION=2024-01-01
VITE_SANITY_TOKEN=
```

### Gateway / servicios

```dotenv
APP_ENV=development
JWT_SECRET_KEY=dev-monolith-jwt-secret-change-this
JWT_SECRET=dev-monolith-jwt-secret-change-this
SECRET_KEY=dev-monolith-secret-change-this
JWT_ALGORITHM=HS256
NOTIFICATION_WEBHOOK_API_KEY=dev-monolith-webhook-key
ALLOWED_WEBHOOK_KEYS=payments:dev-monolith-webhook-key
```

## Docker local

```bash
docker compose -f docker/compose/local-prod.yml up --build -d
```

Abrir:

- Storefront: [http://localhost:8080](http://localhost:8080)
- Gateway: [http://localhost:5000](http://localhost:5000)
- Health: [http://localhost:5000/health](http://localhost:5000/health)

Parar:

```bash
docker compose -f docker/compose/local-prod.yml down
```

## Rutas base del gateway

- `/auth`
- `/catalog`
- `/cart`
- `/orders`
- `/notifications`
- `/payments`

## Calidad y validacion

### Contratos backend

```bash
pnpm run test:contracts
```

### Documentacion operativa

```bash
pnpm run test:ops:docs
```

### E2E del frontend

```bash
pnpm run test:web:e2e
```

### E2E del monolito

```bash
set MONOLITH_E2E=1
pnpm run test:e2e:monolith
```

## Runbooks y operacion

- Secretos y JWT: `docs/security/SECRET_ROTATION_RUNBOOK.md`
- Incidentes: `docs/operations/INCIDENT_RESPONSE_RUNBOOK.md`
- Politica de migraciones: `docs/db/MIGRATION_POLICY.md`
- SLOs y Prometheus: `docs/observability/SLOS.md`
- Load testing: `docs/performance/LOAD_TESTING.md`

## Layout actual

```text
web/
sanity/
monolith_fastapi/
login_jwt/
sanity_services/
carrito/
order-service/
notification-service/
payment-service/
shared/
scripts/
docker/
docs/
tests/
```
