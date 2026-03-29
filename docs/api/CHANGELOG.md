# API Changelog

## 2026-02-24

### auth v1.0.0
- Baseline OpenAPI published.
- Endpoints formalized: register, login, refresh, logout, profile.

### catalog v1.0.0
- Baseline OpenAPI published.
- Endpoints formalized: products, search, categories, featured, on-sale, related, stats.
- Added `POST /catalog/api/products/query` (development-only) to align frontend contract.

### cart v1.0.1
- Baseline OpenAPI published.
- Endpoints formalized: create/get cart, items CRUD, prices, merge, checkout.
- Removed stale legacy docs route from the published contract to match the FastAPI runtime.

### orders v1.0.0
- Baseline OpenAPI published.
- Endpoints formalized: list/create/get order, statuses, timeline, pay, ship, cancel.

### payments v1.0.0
- Baseline OpenAPI published.
- Endpoints formalized: create/confirm/refund/cancel payment, lookups, health/ready/metrics, webhooks.

### notifications v1.0.0
- Baseline OpenAPI published.
- Endpoints formalized: list/get/retry notifications, test notify, webhooks, health, metrics.
