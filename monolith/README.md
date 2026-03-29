# Monolith Backend (Option 1: Keep Sanity)

Este backend corre `auth`, `catalog`, `cart`, `orders`, `notifications` y `payments` en un solo proceso FastAPI/ASGI.
Sanity Studio/CMS se mantiene separado en `/sanity`.

## Endpoints base

- `GET /` estado del monolito
- `GET /health` salud agregada

## Servicios montados

- Auth: base `/auth`
- Catalog (sanity_services): base `/catalog`
- Cart (shooping): base `/cart`
- Orders: base `/orders`
- Notifications: base `/notifications`
- Payments: base `/payments`

## Ejemplos

- Registro auth: `POST /auth/auth/register`
- Login auth: `POST /auth/auth/login`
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
copy monolith\.env.example monolith\.env
python monolith_fastapi\run.py
```

Monolito: `http://localhost:5000`

## Entorno y dependencias unificadas
- Virtualenv unico del repo: `/.venv`
- Requirements unico del repo: `/requirements.txt`

## Arranque estricto (recomendado)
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

- El gateway operativo vive en `monolith_fastapi/`; `monolith/` se conserva como alias de compatibilidad.
- La app usa carga dinamica para evitar colisiones de imports entre servicios legacy.
- `payment-service` se carga al final y se mantiene en memoria porque usa imports relativos perezosos.
- Si un modulo no carga por dependencias faltantes, el monolito sigue levantando y lo reporta en `GET /health`.
