# CI/CD Quality Gates (Production Baseline)

## Purpose
Enforce non-regression and production readiness checks before merge/deploy.

## Required Gates
1. Backend contracts:
   - `pytest tests/contracts -q`
2. Secret manager production preflight (when configured):
   - `python scripts/security/verify_secret_manager.py`
3. Frontend quality:
   - `pnpm --dir ./web quality:prod`
4. Frontend browser E2E:
   - `pnpm --dir ./web test:e2e`
5. Security scans:
   - `pip-audit -r requirements.txt`
   - `bandit -r ...`
   - `pnpm --dir ./web audit --audit-level=high`

## Workflows
- Pull Request / Push:
  - `.github/workflows/ci.yml`
- Scheduled operations:
  - `.github/workflows/ops-scheduled.yml`

## Branch Protection Recommendation
- Require successful checks:
  - `Backend Contracts`
  - `Web Quality + E2E`
  - `Security Scans (SAST + Dependencies)`
