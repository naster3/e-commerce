# SLOs and Alerting Model (Production)

## Objective
Define measurable SLOs for availability, latency (p95), and error rate by service, with PromQL-compatible indicators.

## Scope
- `auth` (`/auth`)
- `catalog` (`/catalog`)
- `cart` (`/cart`)
- `orders` (`/orders`)
- `notifications` (`/notifications`)
- `payments` (`/payments`)

## Measurement Windows
- Fast burn: 5m
- Standard window: 30m
- Reporting window: 30d

## SLO Targets

| Service | Availability SLO | Error Rate SLO | Latency SLO (p95) |
|---|---:|---:|---:|
| auth | 99.9% | < 1.0% 5xx | < 500ms |
| catalog | 99.9% | < 1.0% 5xx | < 700ms |
| cart | 99.9% | < 1.0% 5xx | < 800ms |
| orders | 99.9% | < 1.0% 5xx | < 1000ms |
| notifications | 99.5% | < 2.0% failures | < 1200ms provider p95 |
| payments | 99.9% | < 1.0% 5xx | < 1200ms |

## Core SLIs (PromQL)

### Availability
Use `up` by scrape job.
```promql
avg_over_time(up{job="orders-service"}[30d])
```

### HTTP Error Rate
For services instrumented by `prometheus_flask_exporter`:
```promql
sum(rate(flask_http_request_total{job="orders-service",status=~"5.."}[5m]))
/
sum(rate(flask_http_request_total{job="orders-service"}[5m]))
```

### HTTP Latency p95
```promql
histogram_quantile(
  0.95,
  sum(rate(flask_http_request_duration_seconds_bucket{job="orders-service"}[5m])) by (le)
)
```

### Notification Failure Ratio
```promql
sum(rate(notifications_failed_total[5m]))
/
clamp_min(sum(rate(notifications_total[5m])), 1)
```

### Notification Provider Latency p95
```promql
histogram_quantile(
  0.95,
  sum(rate(provider_latency_seconds_bucket[5m])) by (le)
)
```

### Payment Decline Ratio (business health)
```promql
sum(rate(payment_declined_total[5m]))
/
clamp_min(sum(rate(payment_total[5m])), 1)
```

## Alert Strategy
- `warning`: SLO trend breach in fast window.
- `critical`: sustained breach in 15m+ or hard down condition.

Reference alert rules:
- `infra/observability/prometheus/alerts/monolith-slo-alerts.yml`

## Dashboards
Grafana dashboard files:
- `infra/observability/grafana/dashboards/auth-service.json`
- `infra/observability/grafana/dashboards/catalog-service.json`
- `infra/observability/grafana/dashboards/cart-service.json`
- `infra/observability/grafana/dashboards/orders-service.json`
- `infra/observability/grafana/dashboards/notifications-service.json`
- `infra/observability/grafana/dashboards/payments-service.json`

## Operational Notes
- For payments, HTTP SLI is scraped from `/payments/internal/metrics`.
- Keep business counters (`/payments/metrics`) for conversion/decline visibility.
- Always calibrate thresholds with staging load tests before production rollout.
