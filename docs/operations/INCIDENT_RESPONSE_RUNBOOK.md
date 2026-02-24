# Incident Response Runbook (Payments / Queue / DB)

## Purpose
Provide a standard incident response process for critical production failures in:
- Payment flow
- Messaging queue (RabbitMQ / async workers)
- Database availability and performance

This runbook complements `docs/security/SECRET_ROTATION_RUNBOOK.md`.

## Scope
Applies to monolith modules:
- `payment-service`
- `notification-service`
- `order-service`
- `shooping`
- gateway `monolith`

## Severity Levels
- `SEV-1`: checkout/pago caído, data corruption risk, or full platform outage.
- `SEV-2`: degraded payment success rate, queue backlog growing fast, partial DB instability.
- `SEV-3`: localized degradation with workaround available.

## Roles
- Incident Commander (IC): decision owner.
- Tech Lead: technical triage and mitigation.
- Scribe: timeline and evidence.
- Comms Owner: stakeholder/user updates.

## Initial Triage (first 10 minutes)
1. Confirm incident scope:
   - affected endpoints
   - affected services
   - start time and blast radius
2. Check health quickly:
   - `/health`
   - `/payments/health`
   - `/notifications/api/v1/health`
   - `/orders/api/v1/health`
   - `/cart/api/v1/health`
3. Freeze risky deploys and migrations.
4. Open incident channel + ticket with severity.
5. Assign roles and start status updates every 15 minutes.

## Common Diagnostics
- API error/latency:
  - inspect `5xx`, `401`, timeout spikes.
- Payment path:
  - `POST /payments/api/payments/create`
  - approved/declined/error ratio.
- Queue path:
  - queue depth, consumer lag, requeue/retry rates.
- DB path:
  - connection pool exhaustion
  - lock waits / slow queries
  - replication lag (if applicable)

## Playbook A: Payment Incident
### Symptoms
- sharp drop in payment approvals
- increased `DECLINED/ERROR` for normal traffic
- timeout increase on payment create/refund

### Actions
1. Validate upstream gateway health and credentials.
2. Switch to safe degraded mode if available:
   - temporarily prefer mock/safe fallback only in non-prod or controlled emergency policy.
3. Increase outbound HTTP resilience knobs carefully:
   - `HTTP_CONNECT_TIMEOUT`
   - `HTTP_READ_TIMEOUT`
   - `HTTP_RETRY_ATTEMPTS`
4. Verify idempotency behavior remains correct.
5. If external dependency outage is confirmed:
   - activate customer-facing fallback messaging
   - pause non-critical retries to reduce pressure.

### Exit Criteria
- payment success rate back to baseline
- p95 latency within threshold
- no data mismatch between order/payment status

## Playbook B: Queue / Notification Incident
### Symptoms
- queue backlog growth
- delayed notifications
- repeated consumer reconnect failures

### Actions
1. Check broker reachability and credentials.
2. Verify consumer process is running and subscribed.
3. Inspect dead-letter / retry behavior.
4. Temporarily scale consumers or increase worker throughput.
5. Protect downstream systems:
   - tune retry backoff
   - cap aggressive retries.

### Exit Criteria
- backlog trending down to normal
- notification delay within SLA
- no uncontrolled retry storm

## Playbook C: Database Incident
### Symptoms
- pool timeout errors
- connection refused / too many connections
- lock contention and slow query spikes

### Actions
1. Check DB health and current connection count.
2. Apply controlled runtime tuning:
   - `DB_POOL_SIZE`
   - `DB_MAX_OVERFLOW`
   - `DB_POOL_TIMEOUT`
   - `DB_CONNECT_TIMEOUT`
3. Identify and stop abusive traffic pattern if needed.
4. Defer heavy background jobs.
5. If migration-related:
   - stop rollout
   - execute DB rollback plan (`docs/db/ROLLBACK_STRATEGY.md`).

### Exit Criteria
- connection pool stable
- no sustained pool timeout errors
- latency/error metrics back within limits

## Rollback Triggers
Execute rollback when:
- mitigation worsens error rate or latency for >5 minutes
- data consistency risk appears
- SEV-1 persists beyond 15 minutes without positive trend

Rollback options:
- revert recent config/secret/version deployment
- revert problematic migration per rollback strategy
- restore previous stable service image/config

## Communication Template
- Status: `Investigating | Mitigating | Monitoring | Resolved`
- Impact: endpoints/users/orders affected
- Current risk: high/medium/low
- Next update ETA

## Recovery Validation
Mandatory checks before closing incident:
1. health endpoints green.
2. critical synthetic flow passes:
   - login -> cart -> checkout -> payment -> notification.
3. no error spike in the last 30 minutes.
4. backlog and DB load normalized.

## Postmortem (within 48h)
- timeline (UTC)
- root cause
- contributing factors
- what worked / what failed
- corrective actions with owners and due dates
- tests/alerts/runbook updates required
