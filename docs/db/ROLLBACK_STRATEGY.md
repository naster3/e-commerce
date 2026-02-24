# Rollback Strategy

## Principios

1. Rollback primero de aplicacion, luego de esquema.
2. Cambios destructivos deben entrar en 2 fases:
   - fase A: expand (compatibilidad),
   - fase B: contract (limpieza posterior).
3. Toda migracion debe tener rollback definido o justificacion explicita.

## Runbook rapido

1. Detectar fallo (error rate/latencia/sql exceptions).
2. Congelar despliegues.
3. Revertir servicio aplicacion a version previa.
4. Ejecutar rollback DB del servicio afectado:
   - SQL services: script en `migrations/rollback/*_down.sql`
   - Alembic: `alembic downgrade <target_revision>`
5. Verificar salud:
   - health endpoint,
   - queries criticas,
   - integridad de datos.

## Nota de seguridad

- Para migraciones con perdida de datos potencial, usar backup+restore en lugar de down script directo.
- Rollback de datos y rollback de esquema no son equivalentes: validar ambos.
