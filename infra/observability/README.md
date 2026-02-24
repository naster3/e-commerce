# Observability Assets

This folder contains production-oriented observability artifacts:

- Prometheus scrape config:
  - `prometheus/prometheus.monolith.yml`
- Prometheus alert rules:
  - `prometheus/alerts/monolith-slo-alerts.yml`
- Grafana dashboards (one per service):
  - `grafana/dashboards/auth-service.json`
  - `grafana/dashboards/catalog-service.json`
  - `grafana/dashboards/cart-service.json`
  - `grafana/dashboards/orders-service.json`
  - `grafana/dashboards/notifications-service.json`
  - `grafana/dashboards/payments-service.json`

## Notes
- Payment HTTP SLO metrics are exposed at `/payments/internal/metrics`.
- Payment business counters remain at `/payments/metrics`.
- SLO definitions and target thresholds are documented in:
  - `docs/observability/SLOS.md`
