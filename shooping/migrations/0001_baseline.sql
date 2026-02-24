-- shopping-service baseline (production)
-- PostgreSQL-focused baseline

CREATE EXTENSION IF NOT EXISTS pgcrypto;

CREATE TABLE IF NOT EXISTS carts (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  user_id VARCHAR(255),
  currency VARCHAR(3) NOT NULL DEFAULT 'DOP',
  status VARCHAR(20) NOT NULL DEFAULT 'active',
  discount_total NUMERIC(10,2) NOT NULL DEFAULT 0.00,
  tax_total NUMERIC(10,2) NOT NULL DEFAULT 0.00,
  shipping_total NUMERIC(10,2) NOT NULL DEFAULT 0.00,
  metadata JSONB NOT NULL DEFAULT '{}'::jsonb,
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS ix_carts_user_id ON carts (user_id);
CREATE INDEX IF NOT EXISTS ix_carts_status ON carts (status);

CREATE TABLE IF NOT EXISTS cart_items (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  cart_id UUID NOT NULL REFERENCES carts (id) ON DELETE CASCADE,
  sku VARCHAR(100) NOT NULL,
  name VARCHAR(255) NOT NULL,
  qty INTEGER NOT NULL,
  unit_price NUMERIC(10,2) NOT NULL,
  discounts JSONB NOT NULL DEFAULT '[]'::jsonb,
  metadata JSONB NOT NULL DEFAULT '{}'::jsonb
);

CREATE INDEX IF NOT EXISTS ix_cart_items_cart_id ON cart_items (cart_id);
CREATE INDEX IF NOT EXISTS ix_cart_items_sku ON cart_items (sku);
