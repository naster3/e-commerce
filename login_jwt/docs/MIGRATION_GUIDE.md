# Migration Guide

Este archivo se conserva solo como nota historica.

La migracion desde el layout legacy hacia FastAPI ya esta cerrada en `login_jwt`. La estructura que hoy manda es:

```text
login_jwt/
├── app.py
├── fastapi/
├── core/
├── domain/
├── postman/
└── tests/
```

Puntos importantes:

- No existe ya una capa activa basada en Flask.
- Las rutas canonicas viven en `login_jwt/fastapi/routers/`.
- `fastapi_app.py` solo existe como alias de compatibilidad.
- Las referencias antiguas a `routes/`, `utils/` y a una app de tareas ya no aplican.

Si necesitas ejecutar el servicio, usa `../README.md` como fuente de verdad.
