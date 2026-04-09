# Monolith FastAPI Gateway

Este directorio contiene el gateway FastAPI/ASGI real del monorepo.
Monta `auth`, `catalog`, `cart`, `orders`, `notifications` y `payments`
en un solo proceso, mientras Sanity Studio/CMS se mantiene separado en
`/sanity`.

## Endpoints base

- `GET /` estado del gateway
- `GET /health` salud agregada

## Servicios montados

- Auth: base `/auth`
- Catalog (`sanity_services`): base `/catalog`
- Cart (`shooping`): base `/cart`
- Orders: base `/orders`
- Notifications: base `/notifications`
- Payments: base `/payments`

## Ejemplos

- Registro auth: `POST /auth/register`
- Login auth: `POST /auth/login`
- Productos: `GET /catalog/api/products`
- Carrito health: `GET /cart/api/v1/health`
- Listar ordenes: `GET /orders/api/v1/orders`
- Crear pago: `POST /payments/api/payments/create`
- Health notifications: `GET /notifications/api/v1/health`

## Run local

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
copy monolith_fastapi\.env.example monolith_fastapi\.env
python monolith_fastapi\run.py
```

Gateway: `http://localhost:5000`

## Entorno y dependencias unificadas

- Virtualenv unico del repo: `/.venv`
- Requirements unico del repo: `/requirements.txt`

## Arranque estricto

- `MONOLITH_STRICT_STARTUP=true` hace fallar el arranque si falta un servicio requerido.
- `MONOLITH_REQUIRED_SERVICES` controla la lista requerida (csv), por defecto: `auth,catalog,cart,orders,notifications,payments`.
- Para permitir arranque degradado: `MONOLITH_STRICT_STARTUP=false`.

## Arranque unificado desde la raiz

```bash
pnpm run dev:all
```

Detener:

```bash
pnpm run dev:all:stop
```

## Notas tecnicas

- El gateway usa carga dinamica para evitar colisiones de imports entre servicios aislados.
- `payment-service` se carga al final y se mantiene en memoria porque usa imports relativos perezosos.
- Si un modulo no carga por dependencias faltantes, el gateway sigue levantando y lo reporta en `GET /health`.
