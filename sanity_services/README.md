# Sanity Catalog Service

Servicio de catalogo del monorepo `e-commerce`. Expone productos almacenados en Sanity CMS y corre sobre FastAPI/ASGI.

> Nota: el proyecto usa un solo entorno Python compartido en `/.venv` y un solo `requirements.txt` en la raiz.

## Resumen

- Servicio HTTP de solo lectura para catalogo de productos.
- Implementacion FastAPI con rutas en `sanity_services/fastapi/`.
- Logica principal separada en `application`, `infrastructure` y `domain`.
- Se monta en el gateway principal bajo `/catalog`.

## Rutas en el monolito

Cuando el gateway principal esta levantado, este servicio queda expuesto en:

- Base del servicio: `http://127.0.0.1:5000/catalog`
- Health: `http://127.0.0.1:5000/catalog/health`
- Docs del servicio: `http://127.0.0.1:5000/catalog/docs`
- Productos: `http://127.0.0.1:5000/catalog/api/products`

Si ejecutas solo este servicio, las rutas quedan directamente bajo `http://127.0.0.1:5001`.

## Stack

- FastAPI
- Uvicorn
- requests
- Sanity CMS API
- pytest

## Estructura

```text
sanity_services/
|-- app.py                            # Entrypoint ASGI del servicio
|-- fastapi/                          # App FastAPI nativa
|-- application/services/             # Casos de uso de catalogo
|-- infrastructure/sanity/            # Cliente HTTP hacia Sanity
|-- domain/validators/                # Reglas de validacion
|-- config/                           # Configuracion del servicio
|-- core/                             # Wrappers de compatibilidad
|-- services/                         # Wrappers legacy minimos
|-- validators/                       # Wrappers legacy minimos
|-- tests/                            # Tests del servicio
|-- postman/                          # Colecciones y ambientes Postman
|-- docker-compose.yml
|-- docker-deploy.ps1
|-- Dockerfile
`-- fastapi_app.py                    # Alias de compatibilidad
```

## Endpoints principales

```text
GET /health
GET /api/products/
GET /api/products/{product_id}
GET /api/products/search?q=term
GET /api/products/categories
GET /api/products/featured
GET /api/products/on-sale
GET /api/products/stats
GET /api/products/{product_id}/related
POST /api/products/query             # Solo debug/desarrollo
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
python sanity_services\app.py
```

## Variables de entorno relevantes

```dotenv
APP_ENV=development
HOST=0.0.0.0
PORT=5001
DEBUG=false
SANITY_PROJECT_ID=your_project_id
SANITY_DATASET=production
SANITY_TOKEN=your_token
SANITY_API_VERSION=2023-05-03
SANITY_USE_CDN=true
CORS_ORIGINS=http://localhost:5173,http://127.0.0.1:5173
```

Notas:

- `SANITY_PROJECT_ID` y `SANITY_TOKEN` son obligatorios.
- El servicio expone `/api/products/query` solo cuando `DEBUG=true`.
- La configuracion actual aun acepta algunos nombres legacy para compatibilidad, pero no conviene usarlos como interfaz principal.

## Docker

El servicio incluye:

- [docker-compose.yml](C:/Users/manue/OneDrive/Documentos/Code/e-commerce/e-commerce/sanity_services/docker-compose.yml)
- [docker-deploy.ps1](C:/Users/manue/OneDrive/Documentos/Code/e-commerce/e-commerce/sanity_services/docker-deploy.ps1)
- [Dockerfile](C:/Users/manue/OneDrive/Documentos/Code/e-commerce/e-commerce/sanity_services/Dockerfile)

El compose usa contexto de build en la raiz para resolver:

- `requirements.txt` compartido
- paquete `shared/`

## Testing

Desde la raiz del repo:

```bash
.\.venv\Scripts\python.exe -m pytest sanity_services\tests\test_api_security.py tests\unit\test_fastapi_catalog_app.py -q
```

## Estado

Servicio migrado a FastAPI. La ruta principal ya usa `application`, `infrastructure` y `domain` como capas activas; `services/` y `validators/` quedan solo como compatibilidad minima.
