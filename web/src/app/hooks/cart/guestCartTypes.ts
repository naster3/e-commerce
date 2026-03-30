export type Money = {
  amount: string;
  currency: string;
};

export type GuestCartItem = {
  id: string;
  sku: string;
  name: string;
  qty: number;
  unit_price: Money;
  subtotal: Money;
  total: Money;
  metadata?: Record<string, unknown>;
};

export type GuestCartSnapshot = {
  id: string;
  status: string;
  items: GuestCartItem[];
  subtotal: Money;
  discount_total: Money;
  tax_total: Money;
  shipping_total: Money;
  grand_total: Money;
  items_count: number;
};
