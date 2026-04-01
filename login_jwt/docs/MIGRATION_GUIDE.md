# Migration Guide

Esta guia se conserva como referencia historica de la migracion de `login_jwt`
hacia FastAPI. No describe una migracion pendiente; documenta el estado al que
ya llego el servicio.

## Resultado de la migracion

- La capa activa del servicio es FastAPI.
- No existe una aplicacion Flask en uso.
- La composicion HTTP vive en `login_jwt/fastapi/api/`.
- Los wrappers legacy se conservan para no romper imports antiguos ni tests.

## Estructura vigente

```text
login_jwt/
|-- app.py                     # wrapper legacy -> entrypoints.app
|-- fastapi_app.py             # wrapper legacy -> entrypoints.fastapi_app
|-- config.py                  # wrapper legacy -> entrypoints.config
|-- entrypoints/
|   |-- app.py                 # bootstrap y compatibilidad de arranque
|   |-- config.py              # wrapper tipado hacia core.config
|   `-- fastapi_app.py         # alias legacy del app factory
|-- core/
|   `-- config.py              # configuracion canonica del servicio
|-- fastapi/
|   |-- api/
|   |   |-- app.py             # composicion FastAPI
|   |   `-- routers/           # rutas canonicas del servicio
|   |-- app.py                 # wrapper legacy -> fastapi.api.app
|   |-- dependencies.py
|   |-- http.py
|   |-- models.py
|   |-- schemas.py
|   |-- security.py
|   `-- services.py
|-- docs/
|-- migrations/
|-- postman/
`-- tests/
```

## Decisiones que quedaron fijas

- `login_jwt/fastapi/api/routers/` es la ubicacion canonica de rutas.
- `login_jwt/fastapi/routers/` existe solo como capa de compatibilidad.
- `login_jwt/core/config.py` es la fuente de verdad para configuracion.
- `login_jwt/entrypoints/` agrupa arranque, aliases y wrappers historicos.
- Los contratos del servicio siguen expuestos bajo `/auth/*`.

## Piezas legacy que siguen presentes

- `login_jwt/app.py`
- `login_jwt/fastapi_app.py`
- `login_jwt/config.py`
- `login_jwt/fastapi/app.py`
- `login_jwt/fastapi/routers/*`

Esos archivos no son la implementacion principal. Existen para mantener
compatibilidad con imports previos, entrypoints externos y tests del monorepo.

## Que ya no aplica

- Referencias a una app Flask activa.
- Rutas canonicas en `login_jwt/fastapi/routers/`.
- Estructuras antiguas como `routes/`, `utils/` o `domain/` dentro del servicio.

## Fuente de verdad operativa

Para ejecucion, variables de entorno y contrato HTTP, usa como referencia
principal `../README.md`.
