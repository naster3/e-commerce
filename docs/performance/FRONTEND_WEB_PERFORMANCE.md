# Frontend Performance and Synthetic Monitoring

## Scope
- Browser E2E for critical flows: `web/tests/e2e/critical-flows.spec.ts`
- Bundle budget gate: `web/scripts/check-bundle-budget.mjs`
- Synthetic monitoring (LCP/TTFB): `web/scripts/synthetic-monitor.mjs`

## Commands
- E2E browser tests:
  - `pnpm --dir .\\web test:e2e`
- Build budget gate:
  - `pnpm --dir .\\web perf:gate`
- Synthetic monitoring:
  - `pnpm --dir .\\web perf:synthetic`

## Performance Budgets
Budgets are defined in `web/perf-budget.json`.

- Bundle:
  - `entryJsGzipKb`
  - `totalJsGzipKb`
  - `totalCssGzipKb`
- Web Vitals:
  - `lcpMs`
  - `ttfbMs`

## Synthetic Monitoring Runtime
- Base URL: `SYNTHETIC_BASE_URL` (default `http://127.0.0.1:4173`)
- Timeout: `SYNTHETIC_TIMEOUT_MS` (default `30000`)
- Report output: `web/reports/synthetic-monitor.json`

## CI/CD Recommendation
- Run `quality:web:prod` on pull request.
- Run `perf:synthetic` on scheduled pipeline (e.g. every 5-15 min in staging/prod-like).
- Alert on repeated budget failures (3 consecutive samples).

