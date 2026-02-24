# Naster Shoes Store (React + Vite + Tailwind + Sanity)

E-commerce basico de zapatos con catalogo, detalle, carrito y checkout. El frontend consume productos desde Sanity (GROQ) y el carrito persiste en localStorage.

## Stack
- React + Vite
- TailwindCSS
- react-router-dom
- Sanity CMS (Studio en /sanity)
- Monolith backend Flask (auth + catalog + cart + orders + notifications + payments) en `/monolith`

## Features
- Catalogo con busqueda por nombre/marca, filtros y orden.
- Detalle de producto por slug.
- Carrito con cantidades, eliminar y persistencia.
- Checkout con resumen y link opcional a WhatsApp.
- Admin CRUD de productos en Sanity Studio.
- Frontend unificado: modulo commerce en `web/src/features/commerce` y accesible en `/commerce`.

## Como correr el frontend
```bash
cd web
pnpm install
cp .env.example .env
pnpm dev
```
Frontend en: http://localhost:5173

## Levantar todo con un comando (frontend + sanity + monolith)
```bash
pnpm run dev:all
```

Para reiniciar:
```bash
pnpm run dev:all:restart
```

Para detener todo:
```bash
pnpm run dev:all:stop
```

### Variables de entorno (frontend)
```
VITE_MONOLITH_URL=http://127.0.0.1:5000
VITE_SANITY_PROJECT_ID=your_project_id
VITE_SANITY_DATASET=production
VITE_SANITY_API_VERSION=2024-01-01
VITE_SANITY_TOKEN=
```
En produccion `VITE_MONOLITH_URL` es obligatorio.
`VITE_SANITY_TOKEN` es opcional (solo para previews o datasets privados).

## Como correr Sanity Studio
```bash
cd sanity
npm install
cp .env.example .env
npm run dev
```
Studio en: http://localhost:3333

## Como correr backend monolitico
```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
copy monolith\.env.example monolith\.env
python monolith\run.py
```
Backend en: http://localhost:5000

## Secretos y rotacion de claves
- Carga centralizada desde `shared/security/secrets.py`.
- Orden de resolucion:
  - `<SECRET>_FILE` (Docker/K8s secrets)
  - variable de entorno `<SECRET>`
  - Vault KV v2 (si `SECRETS_PROVIDER=vault`)
- Variables globales:
  - `SECRETS_PROVIDER=env|vault`
  - `SECRETS_STRICT=true|false` (por defecto `true` en produccion)
  - `VAULT_ADDR`, `VAULT_TOKEN`, `VAULT_MOUNT`, `VAULT_NAMESPACE`, `VAULT_PREFIX`
- Rotacion JWT (`SharedAuth`):
  - `JWT_ACTIVE_KID`
  - `JWT_SIGNING_KEYS_JSON` (mapa `kid -> signing key`)
  - `JWT_VERIFICATION_KEYS_JSON` (mapa `kid -> verify key`)
- Runbook operativo de rotacion:
  - `docs/security/SECRET_ROTATION_RUNBOOK.md`

## Runbooks operativos
- Secretos/JWT:
  - `docs/security/SECRET_ROTATION_RUNBOOK.md`
- Incidentes generales (pago/cola/DB):
  - `docs/operations/INCIDENT_RESPONSE_RUNBOOK.md`

## Politica de migraciones DB
- Politica unificada: `docs/db/MIGRATION_POLICY.md`
- Baseline de produccion: `docs/db/BASELINE_PRODUCTION.md`
- Estrategia de rollback: `docs/db/ROLLBACK_STRATEGY.md`
- Manifest por servicio: `docs/db/migration_manifest.json`

Regla operativa:
- En produccion, no usar `create_all()` automatico.
- Aplicar migraciones versionadas por servicio y rollback definido.

## Entorno Python unificado (todos los modulos)
- Un solo virtualenv: `/.venv`
- Un solo archivo de dependencias: `/requirements.txt`
- Los `requirements.txt` de cada modulo solo referencian al archivo raiz.

Rutas base del monolito:
- `/auth` (login_jwt)
- `/catalog` (sanity_services)
- `/cart` (shooping)
- `/orders` (order-service)
- `/notifications` (notification-service)
- `/payments` (payment-service)

### Variables de entorno (studio)
```
SANITY_STUDIO_PROJECT_ID=your_project_id
SANITY_STUDIO_DATASET=production
SANITY_STUDIO_API_VERSION=2024-01-01
SANITY_SEED_TOKEN=
```

## Seed rapido (12 productos demo)
Requiere un token con permisos de escritura en el dataset.
```bash
cd sanity
npm run seed
```

## CORS y dataset publico
En Sanity (manage.sanity.io):
- Habilita CORS para `http://localhost:5173`.
- Deja el dataset publico para lectura o configura un token privado si necesitas previews.

## Estructura (layout real actual)
Top-level del repo:
- `web/` frontend React + Vite
- `sanity/` Sanity Studio CMS
- `monolith/` gateway Flask que monta los servicios
- `login_jwt/` servicio auth
- `sanity_services/` servicio catalogo/productos
- `shooping/` servicio carrito
- `order-service/` servicio ordenes
- `notification-service/` servicio notificaciones
- `payment-service/` servicio pagos
- `shared/` utilidades compartidas entre servicios
- `requirements.txt` dependencias Python unificadas
- `run-all.ps1` / `stop-all.ps1` scripts de arranque/parada

Frontend (`web/`):
- `web/src/app/` shell de app y router (`/` y `/commerce/*`)
- `web/src/pages/` flujo storefront clasico
- `web/src/features/commerce/` modulo commerce integrado
- `web/src/components/`, `web/src/legacy/`, `web/src/lib/`, `web/src/shared/`
- `web/public/` assets publicos

Backend monolitico modular:
- el gateway corre desde `monolith/run.py`
- monta servicios en:
  - `/auth` -> `login_jwt`
  - `/catalog` -> `sanity_services`
  - `/cart` -> `shooping`
  - `/orders` -> `order-service`
  - `/notifications` -> `notification-service`
  - `/payments` -> `payment-service`

## Deploy
- Frontend: Vercel o Netlify
- Sanity Studio: Sanity Hosted (sanity deploy)

## E2E runtime del monolito
Con servicios levantados:
```bash
set MONOLITH_E2E=1
pnpm run test:e2e:monolith
```

## Contratos operativos (obligatorios en produccion)
```bash
pnpm run test:contracts
pnpm run test:ops:docs
```

## Pruebas de carga y resiliencia
- Guía operativa:
  - `docs/performance/LOAD_TESTING.md`
- Suite:
  - `tests/load/test_monolith_load_resilience.py`

## Observabilidad operativa (SLOs, alertas, dashboards)
- SLOs por servicio y consultas PromQL:
  - `docs/observability/SLOS.md`
- Configuración Prometheus:
  - `infra/observability/prometheus/prometheus.monolith.yml`
- Reglas de alertas:
  - `infra/observability/prometheus/alerts/monolith-slo-alerts.yml`
- Dashboards Grafana por servicio:
  - `infra/observability/grafana/dashboards/*.json`

## Seeds rapidos
Crea al menos 12 productos en Sanity con:
- name, slug, brand, category, price, description, sizes, colors, images, stock, isFeatured, createdAt
