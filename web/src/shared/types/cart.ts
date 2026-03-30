import type { MoneyLike } from './money';

export type CartApiItem = {
  id?: string;
  sku?: string;
  name?: string;
  qty?: number;
  unit_price?: MoneyLike;
  unitPrice?: string | number;
  subtotal?: MoneyLike;
  metadata?: Record<string, unknown>;
};
