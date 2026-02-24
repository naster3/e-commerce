# Database Backup/Restore Drill Runbook

## Objective
Validate production readiness for backup, restore, and rollback with measurable RTO/RPO.

## Scope
- `login_jwt`
- `notification-service`
- `shooping`
- `order-service`
- `payment-service`

## Frequency
- Full drill: monthly.
- Partial drill (single service): weekly.

## Targets
- RTO target: <= 30 minutes.
- RPO target: <= 5 minutes.

## Drill Procedure
1. Capture pre-drill baseline (service health, migration head, latest backup timestamp).
2. Trigger backup snapshot for target database(s).
3. Restore into isolated drill environment.
4. Run migration checksum and schema integrity checks.
5. Execute smoke tests:
   - auth login/register
   - catalog query
   - cart read/write
   - order create/read
   - payment create/refund mock
6. Execute rollback simulation for latest migration.
7. Measure and record:
   - backup duration
   - restore duration
   - validation duration
   - total outage-equivalent time
8. Attach evidence using `DRILL_EVIDENCE_TEMPLATE.md`.

## Rollback Criteria
- Data integrity mismatch.
- Migration head mismatch.
- Critical smoke test failure.

## Post-Drill Actions
- File postmortem with action items and owners.
- Update migration and incident docs if gaps were found.

