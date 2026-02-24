# Load Testing and Runtime Tuning

## Objective
Validate resilience under load for critical paths:
- Cart checkout
- Payment creation
- Notification webhook ingestion

Using runtime metrics to tune:
- HTTP timeouts
- DB pool sizing
- retry limits

## Prerequisites
- Monolith and dependencies running.
- Valid webhook key for notifications.
- Test mode enabled:
  - `MONOLITH_LOAD=1`

## Command
```bash
set MONOLITH_LOAD=1
set MONOLITH_BASE_URL=http://127.0.0.1:5000
set MONOLITH_NOTIFICATION_WEBHOOK_KEY=your-webhook-key
set MONOLITH_LOAD_CONCURRENCY=6
set MONOLITH_LOAD_ITERATIONS=8
python -m pytest tests/load/test_monolith_load_resilience.py -q -m load
```

Report output:
- `tests/load/reports/monolith_load_report.json`

## Thresholds (env configurable)
- `MONOLITH_LOAD_MAX_ERROR_RATE` (default `0.05`)
- `MONOLITH_LOAD_MAX_P95_MS_CHECKOUT` (default `2500`)
- `MONOLITH_LOAD_MAX_P95_MS_PAYMENT` (default `3500`)
- `MONOLITH_LOAD_MAX_P95_MS_NOTIFICATION` (default `1500`)

## Runtime Tuning Knobs

### DB Pools (order/shooping/notification/payment)
- `DB_POOL_SIZE`
- `DB_MAX_OVERFLOW`
- `DB_POOL_RECYCLE`
- `DB_POOL_TIMEOUT`
- `DB_CONNECT_TIMEOUT`

### HTTP Client (payment outbound integrations)
- `HTTP_CONNECT_TIMEOUT`
- `HTTP_READ_TIMEOUT`
- `HTTP_POOL_CONNECTIONS`
- `HTTP_POOL_MAXSIZE`
- `HTTP_RETRY_ATTEMPTS`
- `HTTP_RETRY_BASE_DELAY_SECONDS`
- `HTTP_RETRY_MAX_DELAY_SECONDS`

## Practical Tuning Process
1. Run baseline load test and save report.
2. Inspect p95 and error rate by flow.
3. If timeouts dominate:
   - increase pool sizes first,
   - then raise connect/read timeout moderately.
4. If 5xx dominates:
   - reduce concurrency burst,
   - verify downstream health and retry policies.
5. Re-run and compare report deltas.
6. Promote only when thresholds pass consistently in staging and then production canary.
