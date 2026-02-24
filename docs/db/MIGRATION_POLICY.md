# DB Migration Policy (Monolito Modular)

Esta politica define una regla unica para todos los servicios de datos:

1. `production`: nunca usar `create_all()` ni bootstrap ORM automatico.
2. Todos los cambios de esquema pasan por migraciones versionadas por servicio.
3. Cada migracion debe tener estrategia de rollback documentada.
4. El estado baseline de produccion se fija en `docs/db/migration_manifest.json`.
5. CI debe validar que:
   - existe baseline por servicio,
   - existe rollback (o downgrade en Alembic),
   - los servicios con ORM auto-bootstrap lo tengan protegido por flag.

## Convenciones

- Versionado:
  - SQL scripts: `0001_*`, `0002_*`, ...
  - Alembic: `revision` incremental y `down_revision` obligatorio.
- Archivos:
  - Migraciones: `<service>/migrations/`
  - Rollback SQL: `<service>/migrations/rollback/`
- Flags de runtime:
  - `PAYMENT_AUTO_CREATE_SCHEMA`
  - `NOTIFICATION_AUTO_CREATE_SCHEMA`
  - `SHOPPING_AUTO_CREATE_SCHEMA`
  - `AUTH_AUTO_CREATE_SCHEMA`
  - fallback global: `AUTO_CREATE_SCHEMA`

## Regla operativa

- Dev/Test:
  - auto-create permitido solo si flag lo habilita (default: enabled para non-prod).
- Prod:
  - auto-create deshabilitado por defecto.
  - despliegue bloqueado si baseline y migraciones no estan alineadas.
