# Shopping Cart Service

Servicio de carrito del monorepo `e-commerce`. Esta implementacion corre sobre FastAPI/ASGI y se monta en el gateway principal bajo `/cart`.

> Nota: el proyecto usa un solo entorno Python compartido en `/.venv` y un solo archivo `requirements.txt` en la raiz.

## Resumen

- Servicio backend para crear carritos, agregar items, calcular precios y hacer checkout.
- Implementacion modular con capas `application`, `domain`, `infrastructure`, `schemas` y `fastapi`.
- Version HTTP actual: `v1`.
- Prefijo real del servicio: `/api/v1`.

## Rutas en el monolito

Cuando el gateway principal esta levantado, este servicio queda expuesto en:

- Base del servicio: `http://127.0.0.1:5000/cart`
- Health: `http://127.0.0.1:5000/cart/api/v1/health`
- Docs del servicio: `http://127.0.0.1:5000/cart/docs`

Si ejecutas solo este servicio, las rutas quedan directamente bajo `http://127.0.0.1:5000`.

## Stack

- FastAPI
- Uvicorn
- Pydantic
- SQLAlchemy 2.x
- Redis
- PyJWT
- pytest

## Estructura

```text
carrito/
|-- app.py                    # Entrypoint publico del servicio
|-- fastapi/                  # App FastAPI, dependencias y rutas HTTP
|-- application/              # Casos de uso y servicios
|-- domain/                   # Entidades y reglas de negocio
|-- infrastructure/           # Persistencia, cache y runtime
|-- schemas/                  # Esquemas Pydantic
|-- tests/                    # Tests del servicio
|-- docs/                     # Documentacion del servicio
|-- postman/                  # Colecciones y ambientes Postman
|-- pyproject.toml
|-- requirements.txt
`-- Dockerfile
```

## Endpoints principales

```text
GET    /api/v1/health
POST   /api/v1/carts
GET    /api/v1/carts/{cart_id}
POST   /api/v1/carts/{cart_id}/items
PATCH  /api/v1/carts/{cart_id}/items/{item_id}
DELETE /api/v1/carts/{cart_id}/items/{item_id}
GET    /api/v1/carts/{cart_id}/prices
POST   /api/v1/carts/{cart_id}/merge
POST   /api/v1/carts/{cart_id}/checkout
```

Todos los endpoints de escritura y lectura del carrito requieren autenticacion. En el monolito eso normalmente llega a traves del flujo `/auth`.

## Como ejecutarlo

### Opcion 1: levantar todo el proyecto

Desde la raiz del repo:

```bash
pnpm run dev:all
```

Esto levanta frontend, Sanity y el gateway FastAPI principal.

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
python carrito\app.py
```

Por defecto este servicio usa `APP_HOST` y `APP_PORT`. Si no defines `APP_PORT`, escucha en `5000`.

## Variables de entorno relevantes

```dotenv
APP_ENV=development
APP_HOST=0.0.0.0
APP_PORT=5000
DATABASE_URL=sqlite:///./.runtime/data/cart_service.db
REDIS_URL=redis://localhost:6379/0
JWT_SECRET_KEY=change-me
SHOPPING_AUTO_CREATE_SCHEMA=true
```

Notas:

- `APP_ENV`, `APP_HOST` y `APP_PORT` son los nombres preferidos.
- El servicio aun acepta algunos nombres legacy para compatibilidad, pero no conviene documentarlos como interfaz principal.
- En desarrollo puede crear esquema automaticamente si `SHOPPING_AUTO_CREATE_SCHEMA=true`.

## Ejemplos de uso

### Health

```http
GET /api/v1/health
```

### Crear carrito

```http
POST /api/v1/carts
Content-Type: application/json

{
  "user_id": "user123",
  "currency": "DOP"
}
```

### Agregar item

```http
POST /api/v1/carts/{cart_id}/items
Content-Type: application/json

{
  "sku": "SHIRT-001",
  "name": "Camisa azul",
  "qty": 2,
  "unit_price": "29.99"
}
```

### Calcular precios

```http
GET /api/v1/carts/{cart_id}/prices
```

### Checkout

```http
POST /api/v1/carts/{cart_id}/checkout
```

## Reglas de negocio

- Un carrito puede estar en estados `active`, `merged` y `checked_out`.
- Solo carritos `active` pueden modificarse.
- Un carrito sin items no puede hacer checkout.
- La cantidad minima por item es `1`.
- La cantidad maxima por item es `10`.
- Si se agrega el mismo SKU, el servicio acumula la cantidad.
- El ITBIS se calcula al `18%`.

## Testing

Desde la raiz del repo:

```bash
.\.venv\Scripts\python.exe -m pytest carrito\tests -q
```

Pruebas utiles:

- `carrito/tests/integration/test_cart_api.py`
- `carrito/tests/security/test_cart_security.py`
- `carrito/tests/unit/test_entities.py`

## Desarrollo y mantenimiento

- La implementacion HTTP nativa vive en `carrito/fastapi/`.
- `carrito/app.py` es el entrypoint publico del servicio.
- La fuente de verdad para comportamiento HTTP son los tests del servicio y el codigo de `carrito/fastapi/routes.py`.

## Estado

Servicio migrado a FastAPI y alineado con el gateway ASGI principal del proyecto.
