# API Versioning Policy

## Objetivo
Evitar drift entre frontend y backend con reglas estables de versionado y deprecacion.

## Regla de version

- Se usa **SemVer** por servicio en `info.version` del OpenAPI.
- `MAJOR`: cambios incompatibles (breaking).
- `MINOR`: endpoints/campos nuevos backward-compatible.
- `PATCH`: correcciones sin cambio de contrato.

## Version en ruta

- La version funcional del dominio REST se expresa en ruta con prefijo `v1`:
  - Ejemplo: `/orders/api/v1/orders`
- Cambios breaking deben introducir `/v2` manteniendo `/v1` durante ventana de migracion.

## Deprecacion

- Endpoint deprecado debe:
  - mantenerse al menos 1 ciclo menor,
  - documentarse en `docs/api/CHANGELOG.md`,
  - incluir fecha objetivo de retiro.

## Flujo obligatorio de cambios de contrato

1. Actualizar spec OpenAPI del servicio.
2. Actualizar `docs/api/CHANGELOG.md`.
3. Pasar contract tests (`tests/contracts`).
4. Solo entonces actualizar consumidor frontend.
