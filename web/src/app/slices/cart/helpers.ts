import type { Draft } from '@reduxjs/toolkit';
import type { CartPayload, CartState, Money } from './types';
import { getPersistedCartId, persistCartId } from './persistence';

const defaultMoney = (): Money => ({
  amount: '0.00',
  currency: 'DOP',
});

export const createCartInitialState = (): CartState => ({
  cartId: getPersistedCartId(),
  items: [],
  subtotal: defaultMoney(),
  discountTotal: defaultMoney(),
  taxTotal: defaultMoney(),
  shippingTotal: defaultMoney(),
  grandTotal: defaultMoney(),
  status: 'idle',
  itemsCount: 0,
  error: null,
});

export const parseCartError = (error: unknown): unknown => {
  const maybeAxiosError = error as { response?: { data?: unknown }; message?: string };
  return maybeAxiosError.response?.data || maybeAxiosError.message || 'Unexpected error';
};

export const applyCartPayload = (
  state: Draft<CartState>,
  cart: CartPayload,
  nextStatus: string = 'succeeded'
): void => {
  state.cartId = cart.id ? String(cart.id) : state.cartId;
  state.items = cart.items || [];
  state.subtotal = cart.subtotal || defaultMoney();
  state.discountTotal = cart.discount_total || defaultMoney();
  state.taxTotal = cart.tax_total || defaultMoney();
  state.shippingTotal = cart.shipping_total || defaultMoney();
  state.grandTotal = cart.grand_total || defaultMoney();
  state.status = cart.status || nextStatus;
  state.itemsCount = cart.items_count || cart.items?.length || 0;
  state.error = null;

  if (cart.id) {
    persistCartId(String(cart.id));
  }
};
