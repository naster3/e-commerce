import type { GuestCartItem, GuestCartSnapshot, Money } from './guestCartTypes';

export const DEFAULT_CURRENCY = 'DOP';

export function safeNumber(value: unknown): number {
  const num = Number(value);
  return Number.isFinite(num) ? num : 0;
}

export function toMoney(amount: number, currency = DEFAULT_CURRENCY): Money {
  return { amount: amount.toFixed(2), currency };
}

export function clampQty(value: unknown): number {
  const qty = Math.trunc(safeNumber(value));
  if (qty < 1) return 1;
  if (qty > 10) return 10;
  return qty;
}

export function buildGuestCart(items: GuestCartItem[]): GuestCartSnapshot {
  const subtotalAmount = items.reduce((acc, item) => acc + safeNumber(item.total.amount), 0);
  const itemsCount = items.reduce((acc, item) => acc + clampQty(item.qty), 0);
  const subtotal = toMoney(subtotalAmount);
  const discountTotal = toMoney(0);
  const taxTotal = toMoney(0);
  const shippingTotal = toMoney(0);
  const grandTotal = toMoney(subtotalAmount);

  return {
    id: 'guest',
    status: 'active',
    items,
    subtotal,
    discount_total: discountTotal,
    tax_total: taxTotal,
    shipping_total: shippingTotal,
    grand_total: grandTotal,
    items_count: itemsCount,
  };
}
