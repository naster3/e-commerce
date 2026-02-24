-- rollback payment-service migration 001_hardening
-- NOTE: numeric/timestamp type conversions are intentionally not reverted automatically.

DROP INDEX IF EXISTS ix_idempotency_keys_idempotency_key;
DROP INDEX IF EXISTS uq_idempotency_key_scope;
DROP TABLE IF EXISTS idempotency_keys;
