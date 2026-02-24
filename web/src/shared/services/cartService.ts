
import apiClient from '../apiClient';

type CartItemInput = {
  sku?: string;
  qty?: number;
  productId?: string;
  name?: string;
  unitPrice?: MoneyLike;
  unit_price?: MoneyLike;
  price?: MoneyLike;
  metadata?: Record<string, unknown>;
};

type MoneyLike =
  | number
  | string
  | { amount?: number | string; currency?: string }
  | null
  | undefined;

function toMoneyString(value: MoneyLike) {
  const normalizedValue =
    value && typeof value === 'object' && 'amount' in value ? value.amount : value;
  const num = Number(normalizedValue);
  if (!Number.isFinite(num) || num < 0) {
    return '0.00';
  }
  return num.toFixed(2);
}

function toSafeQty(value: number | string | null | undefined) {
  const qty = Number(value);
  if (!Number.isFinite(qty)) return 1;
  return Math.min(10, Math.max(1, Math.trunc(qty)));
}

function toSafeSku({ sku, productId, name }: { sku?: string; productId?: string; name?: string }) {
  const base = String(sku || productId || name || '')
    .trim()
    .replace(/\s+/g, '-')
    .replace(/[^a-zA-Z0-9-_]/g, '')
    .toUpperCase();

  if (base.length >= 3) return base;
  return `SKU-${Date.now()}`;
}

const cartService = {
  getCart: async (cartId: string) => {
    if (!cartId) {
      return cartService.createCart();
    }
    const response = await apiClient.get(`/carts/${cartId}`);
    return response.data;
  },

  createCart: async (
    { userId, currency }: { userId?: string; currency?: string } = {}
  ) => {
    const payload: Record<string, unknown> = {};
    if (userId) payload.user_id = userId;
    if (currency) payload.currency = String(currency).toUpperCase();

    const response = await apiClient.post('/carts', payload);
    return response.data;
  },

  addItem: async (
    cartId: string,
    { sku, qty, productId, name, unitPrice, unit_price, price, metadata }: CartItemInput = {}
  ) => {
    const safeSku = toSafeSku({ sku, productId, name });
    const safeName = String(name || safeSku || productId || 'Item').trim();
    const response = await apiClient.post(`/carts/${cartId}/items`, {
      sku: safeSku,
      name: safeName || 'Item',
      qty: toSafeQty(qty),
      unit_price: toMoneyString(unitPrice ?? unit_price ?? price),
      metadata: {
        ...(metadata || {}),
        ...(productId ? { product_id: productId } : {}),
      },
    });
    return response.data;
  },

  updateItem: async (cartId: string, itemId: string, qty: number) => {
    const response = await apiClient.patch(`/carts/${cartId}/items/${itemId}`, {
      qty: toSafeQty(qty),
    });
    return response.data;
  },

  removeItem: async (cartId: string, itemId: string) => {
    const response = await apiClient.delete(`/carts/${cartId}/items/${itemId}`);
    return response.data;
  },

  clearCart: async (cartId: string) => {
    const cart = await cartService.getCart(cartId);
    const items = Array.isArray(cart?.items) ? cart.items : [];

    for (const item of items) {
      if (!item?.id) {
        continue;
      }
      await apiClient.delete(`/carts/${cartId}/items/${item.id}`);
    }

    return cartService.getCart(cartId);
  },

  calculatePrices: async (cartId: string) => {
    const response = await apiClient.get(`/carts/${cartId}/prices`);
    return response.data;
  },

  checkout: async (cartId: string) => {
    const response = await apiClient.post(`/carts/${cartId}/checkout`);
    return response.data;
  },

  mergeCarts: async (targetCartId: string, sourceCartId: string) => {
    const response = await apiClient.post(`/carts/${targetCartId}/merge`, {
      source_cart_id: sourceCartId,
    });
    return response.data;
  },
};

export default cartService;
