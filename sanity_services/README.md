# Sanity Products API

Servicio Flask para exponer catalogo de productos almacenado en Sanity CMS.

## Requisitos

- Python 3.11+
- Entorno virtual unico en la raiz del repositorio: `./.venv`
- Variables de entorno en `sanity_services/.env` (basado en `sanity_services/.env.example`)

## Instalacion (monolito)

```bash
pip install -r requirements.txt
```

## Ejecucion local

```bash
cd sanity_services
python app.py
```

## Endpoints

- `GET /api/products`
- `GET /api/products/<id>`
- `GET /api/products/search?q=...`
- `GET /api/products/categories`
- `GET /api/products/featured`
- `GET /api/products/on-sale`
- `GET /api/products/<id>/related`
- `GET /api/products/stats`
- `GET /health`

## Estructura

```text
sanity_services/
  api/routes/products/         # Entrypoints modulares de rutas
  application/services/        # Entrypoints modulares de casos de uso
  infrastructure/sanity/       # Entrypoints modulares de cliente Sanity
  domain/validators/           # Entrypoints modulares de validacion
  core/                        # Entrypoints modulares de config/errores
  app.py
  routes/                      # Compatibilidad legacy
  services/                    # Compatibilidad legacy
  validators/                  # Compatibilidad legacy
  config/
  utils/
```

## Docker

El `docker-compose.yml` usa contexto de build en la raiz del monolito para resolver:

- `requirements.txt` compartido
- paquete `shared/`
