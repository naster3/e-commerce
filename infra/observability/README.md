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
- Alertmanager routing:
  - `alertmanager/alertmanager.yml`
- Docker Compose IaC stack:
  - `docker-compose.yml`
- Grafana provisioning:
  - `grafana/provisioning/datasources/prometheus.yml`
  - `grafana/provisioning/dashboards/dashboards.yml`

## Notes
- Payment HTTP SLO metrics are exposed at `/payments/internal/metrics`.
- Payment business counters remain at `/payments/metrics`.
- SLO definitions and target thresholds are documented in:
  - `docs/observability/SLOS.md`

## Quick Start

```bash
docker compose -f infra/observability/docker-compose.yml up -d
```

Endpoints:
- Prometheus: `http://localhost:9090`
- Alertmanager: `http://localhost:9093`
- Grafana: `http://localhost:3000`

## On-Call Routing

Service-level routing is defined in `alertmanager/alertmanager.yml`.
Each service alert should include `service` label with one of:
- `auth`
- `catalog`
- `cart`
- `orders`
- `notifications`
- `payments`
