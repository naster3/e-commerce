# Production Baseline

Fuente de verdad: `docs/db/migration_manifest.json`.

## Baseline actual por servicio

1. `login_jwt`: `0001_baseline`
2. `notification-service`: `0001_baseline`
3. `shooping`: `0001_baseline`
4. `order-service`: `001_initial` (Alembic)
5. `payment-service`: `001_hardening`

## Criterio de "baseline limpio"

- Base vacia + aplicar baseline produce esquema funcional sin pasos manuales.
- No se permiten migraciones ad-hoc fuera del repositorio.
- El baseline debe ser idempotente para bootstrap en entornos nuevos.

## Flujo recomendado de release DB

1. Backup previo (snapshot/logical dump).
2. Aplicar migraciones forward por servicio.
3. Ejecutar smoke checks de esquema y endpoints criticos.
4. Validar tabla/version baseline en observabilidad/ops.
