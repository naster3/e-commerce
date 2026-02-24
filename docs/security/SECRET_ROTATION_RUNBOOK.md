# Secret Rotation Runbook (Production)

## Purpose
Define the standard process to rotate secrets and JWT signing keys in production with zero or minimal downtime, audit evidence, and safe rollback.

## Scope
Applies to:
- Monolith gateway and backend services: `login_jwt`, `sanity_services`, `shooping`, `order-service`, `notification-service`, `payment-service`
- Shared auth layer: `shared/security/auth.py`
- Shared secret resolver: `shared/security/secrets.py`

Secrets in scope:
- `SECRET_KEY`
- `JWT_SECRET_KEY` or JWT keyrings (`JWT_SIGNING_KEYS_JSON`, `JWT_VERIFICATION_KEYS_JSON`, `JWT_ACTIVE_KID`)
- `API_KEY` and service webhook keys
- Third-party provider keys (Stripe, SendGrid, Twilio, AWS, Sanity token)

## Roles
- Incident Commander (IC): owns go/no-go and rollback decision.
- Platform Engineer: applies secret changes in secret manager and runtime.
- Service Owner: validates smoke tests for each module.
- Security Reviewer: confirms evidence and closes rotation ticket.

## Preconditions
- `SECRETS_STRICT=true` in production.
- Secret source configured with external manager in production:
  - `SECRETS_PROVIDER=vault`
  - `SECRETS_PROVIDER=aws-secrets-manager`
  - `SECRETS_PROVIDER=gcp-secret-manager`
- `SECRETS_PROVIDER=env` is only allowed for local development/testing.
- Connectivity preflight passes:
  - `python scripts/security/verify_secret_manager.py`
- Health endpoints returning 200 before change:
  - `/health`
  - `/auth/health`
  - `/catalog/health`
  - `/cart/api/v1/health`
  - `/orders/api/v1/health`
  - `/notifications/api/v1/health`
  - `/payments/health`
- E2E smoke suite available.

## Rotation Calendar
- JWT signing keys: every 30 days.
- Internal API keys and webhook keys: every 60 days.
- Third-party keys and tokens: every 90 days.
- Emergency rotation: immediately after suspected exposure.

Reference windows:
- Primary window: Tuesdays 02:00-04:00 UTC.
- Fallback window: Thursdays 02:00-04:00 UTC.
- Freeze period: no rotations during active incidents or major releases.

## Standard Change Ticket Checklist
- Change ID created and approved.
- Affected secrets listed.
- Rollback owner assigned.
- Validation plan attached.
- Evidence destination defined (ticket links, logs, screenshots).

## Procedure A: JWT Key Rotation (kid-based, no downtime)
1. Generate new key with new `kid` (example: `2026-03`).
2. Add new key to `JWT_SIGNING_KEYS_JSON` and `JWT_VERIFICATION_KEYS_JSON`.
3. Keep previous key in verification ring.
4. Deploy secret update to all auth-consuming services.
5. Keep `JWT_ACTIVE_KID` unchanged for 10 minutes, validate health and auth.
6. Switch `JWT_ACTIVE_KID` to new `kid`.
7. Validate:
   - New login token contains new `kid`.
   - Existing sessions with previous `kid` still validate.
8. Observe for one token TTL window (minimum 60 minutes unless policy says otherwise).
9. Remove old key from `JWT_SIGNING_KEYS_JSON`.
10. After full expiry window, remove old key from `JWT_VERIFICATION_KEYS_JSON`.
11. Record completion and evidence.

## Procedure B: API/Webhook Key Rotation
1. Create new key version.
2. For consumers that support dual-key validation, keep old and new active in overlap window.
3. Roll out new key to callers first, then receivers.
4. Validate 2xx responses for protected integrations.
5. Remove old key after overlap window (recommended 24 hours).

## Procedure C: Third-Party Secret Rotation
1. Create new provider key in vendor console.
2. Update secret manager values.
3. Restart/reload services if required by runtime.
4. Execute service-level smoke test:
   - Payments: create/refund dry run.
   - Notifications: email/sms test event.
   - Catalog: Sanity product query.
5. Revoke old provider key after successful validation.

## Validation Gates (Mandatory)
- Gateway and all service health endpoints are healthy.
- Auth checks:
  - Protected routes reject missing/invalid token (401/403).
  - Valid JWT accepted.
- Contract checks:
  - `pytest tests/contracts/test_openapi_contracts.py -q`
- Runtime smoke:
  - `pytest tests/e2e/test_monolith_modular_runtime.py -q` with `MONOLITH_E2E=1`

## Rollback Criteria
Trigger rollback if any of these occur:
- Sustained auth error rate above baseline for 5 minutes.
- Health endpoint degraded for any critical service.
- Payment or notification critical path fails after key switch.
- Unknown `kid` validation failures after rollout.

## Rollback Plan (Operational)
Target rollback time: <= 15 minutes.

JWT rollback:
1. Set `JWT_ACTIVE_KID` back to previous `kid`.
2. Ensure previous key remains in signing and verification rings.
3. Redeploy/reload secret config.
4. Re-run health and auth smoke checks.

API/webhook rollback:
1. Re-enable previous key in receiver and caller.
2. Revert caller secret references.
3. Validate integration endpoint responses.

Third-party rollback:
1. Restore previous provider key in secret manager.
2. Revoke new key only if it is confirmed faulty.
3. Validate end-to-end flow.

## Evidence and Audit Artifacts
Store in change ticket:
- Rotation timestamp (UTC), environment, affected services.
- Old/new key version IDs (never raw values).
- Validation output snippets.
- Rollback actions (if any) and final status.

## Security Guardrails
- Never commit secret values in Git.
- Only store secret version IDs in logs.
- Enforce least privilege for secret manager access.
- Rotate immediately if secret exposure is suspected.

## Post-Rotation Review
- 24-hour review with service owners.
- Confirm no auth/traffic anomalies.
- Update this runbook when gaps are identified.
