const CART_ID_STORAGE_KEY = 'cartId';

export const getPersistedCartId = (): string | null => {
  if (typeof window === 'undefined') {
    return null;
  }

  return window.localStorage.getItem(CART_ID_STORAGE_KEY);
};

export const persistCartId = (cartId: string): void => {
  if (typeof window === 'undefined') {
    return;
  }

  window.localStorage.setItem(CART_ID_STORAGE_KEY, cartId);
};

export const clearPersistedCartId = (): void => {
  if (typeof window === 'undefined') {
    return;
  }

  window.localStorage.removeItem(CART_ID_STORAGE_KEY);
};
