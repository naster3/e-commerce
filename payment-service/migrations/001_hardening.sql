-- payment-service migration 001: hardening schema update
-- 1) Numeric precision for monetary columns
-- 2) UTC/tz-aware timestamps on key columns (postgres)
-- 3) idempotency_keys table for mutation endpoint replay protection

-- NOTE:
-- - For SQLite, type affinity is dynamic; this script focuses on adding
--   `idempotency_keys`. Column type adjustments are handled in model layer.
-- - For PostgreSQL, run the ALTER statements below.

-- PostgreSQL only:
-- ALTER TABLE payments
--   ALTER COLUMN amount TYPE NUMERIC(12,2) USING ROUND(amount::numeric, 2),
--   ALTER COLUMN refunded_amount TYPE NUMERIC(12,2) USING ROUND(refunded_amount::numeric, 2);
--
-- ALTER TABLE payments
--   ALTER COLUMN created_at TYPE TIMESTAMPTZ USING created_at AT TIME ZONE 'UTC',
--   ALTER COLUMN updated_at TYPE TIMESTAMPTZ USING updated_at AT TIME ZONE 'UTC',
--   ALTER COLUMN processed_at TYPE TIMESTAMPTZ USING processed_at AT TIME ZONE 'UTC',
--   ALTER COLUMN refunded_at TYPE TIMESTAMPTZ USING refunded_at AT TIME ZONE 'UTC';
--
-- ALTER TABLE payment_events
--   ALTER COLUMN created_at TYPE TIMESTAMPTZ USING created_at AT TIME ZONE 'UTC';

CREATE TABLE idempotency_keys (
  id INTEGER PRIMARY KEY,
  idempotency_key VARCHAR(255) NOT NULL,
  method VARCHAR(16) NOT NULL,
  path VARCHAR(255) NOT NULL,
  request_hash VARCHAR(64) NOT NULL,
  response_status INTEGER NOT NULL,
  response_body JSON NOT NULL,
  created_at TIMESTAMP NOT NULL
);

CREATE UNIQUE INDEX uq_idempotency_key_scope
  ON idempotency_keys (idempotency_key, method, path);

CREATE INDEX ix_idempotency_keys_idempotency_key
  ON idempotency_keys (idempotency_key);
