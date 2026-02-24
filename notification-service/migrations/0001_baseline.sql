-- notification-service baseline (production)
-- PostgreSQL-focused baseline

CREATE EXTENSION IF NOT EXISTS pgcrypto;

CREATE TABLE IF NOT EXISTS notifications (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  user_id VARCHAR(255),
  email VARCHAR(255),
  phone_e164 VARCHAR(20),
  event_id VARCHAR(255) UNIQUE,
  event_name VARCHAR(100),
  event_source VARCHAR(100),
  channels JSONB,
  locale VARCHAR(10) DEFAULT 'en',
  template_id VARCHAR(255),
  subject VARCHAR(500),
  body TEXT,
  payload JSONB,
  variables JSONB,
  status VARCHAR(32) NOT NULL DEFAULT 'PENDING',
  attempts INTEGER NOT NULL DEFAULT 0,
  max_attempts INTEGER NOT NULL DEFAULT 5,
  provider_used VARCHAR(50),
  error_message TEXT,
  dedupe_key VARCHAR(500) UNIQUE,
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  sent_at TIMESTAMPTZ,
  failed_at TIMESTAMPTZ
);

CREATE INDEX IF NOT EXISTS ix_notifications_user_id ON notifications (user_id);
CREATE INDEX IF NOT EXISTS ix_notifications_event_id ON notifications (event_id);
CREATE INDEX IF NOT EXISTS ix_notifications_event_name ON notifications (event_name);
CREATE INDEX IF NOT EXISTS ix_notifications_status ON notifications (status);
CREATE INDEX IF NOT EXISTS ix_notifications_dedupe_key ON notifications (dedupe_key);
CREATE INDEX IF NOT EXISTS ix_notifications_created_at ON notifications (created_at);

CREATE TABLE IF NOT EXISTS templates (
  id VARCHAR(255) PRIMARY KEY,
  name VARCHAR(255) NOT NULL,
  description TEXT,
  channel VARCHAR(20) NOT NULL,
  locale VARCHAR(10) DEFAULT 'en',
  event_name VARCHAR(100) NOT NULL,
  subject VARCHAR(500),
  body_html TEXT,
  body_text TEXT NOT NULL,
  variables JSONB,
  example_data JSONB,
  is_active BOOLEAN NOT NULL DEFAULT TRUE,
  version INTEGER NOT NULL DEFAULT 1,
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  created_by VARCHAR(255)
);

CREATE INDEX IF NOT EXISTS ix_templates_channel ON templates (channel);
CREATE INDEX IF NOT EXISTS ix_templates_locale ON templates (locale);
CREATE INDEX IF NOT EXISTS ix_templates_event_name ON templates (event_name);
CREATE INDEX IF NOT EXISTS ix_templates_is_active ON templates (is_active);

CREATE TABLE IF NOT EXISTS user_preferences (
  user_id VARCHAR(255) PRIMARY KEY,
  enabled_channels JSONB,
  disabled_events JSONB,
  locale VARCHAR(10) DEFAULT 'en',
  quiet_hours_start VARCHAR(8),
  quiet_hours_end VARCHAR(8),
  email VARCHAR(255),
  phone_e164 VARCHAR(20),
  rate_limit_overrides JSONB,
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
