import { useEffect, useCallback, useMemo, useState } from 'react';
import { useDispatch, useSelector } from 'react-redux';
import type { AppDispatch } from '../store';
import {
  fetchCart,
  addToCart,
  updateCartItem,
  removeCartItem,
  calculateCartPrices,
  checkoutCart,
  clearCartData,
  selectCart,
  selectCartItems,
  selectCartTotal,
  selectItemsCount,
  selectCartStatus,
  selectCartError,
  selectCartId
} from '../slices/cart.slice';
import { getAccessToken, hasAccessToken } from '../../shared/authStorage';
import { pushGlobalToast } from '../state/uiStore';
import {
  mergeGuestCartIntoBackend,
  type GuestCartItem,
  type Money,
} from './cartGuestMerge';

type CartProductInput = {
  sku?: string;
  id?: string;
  _id?: string;
  slug?: string;
  name?: string;
  unit_price?: number | string;
  unitPrice?: number | string;
  price?: number | string;
  image?: string;
  images?: string[];
  sizes?: string[];
  colors?: string[];
  metadata?: Record<string, unknown>;
};

type AddItemOptions = {
  qty?: number;
  size?: string;
  color?: string;
  metadata?: Record<string, unknown>;
};

type AddItemInput = number | AddItemOptions | undefined;

type GuestCartSnapshot = {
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

const GUEST_CART_STORAGE_KEY = 'naster_guest_cart_v1';
const GUEST_CART_UPDATED_EVENT = 'naster:guest-cart-updated';
const DEFAULT_CURRENCY = 'DOP';

let guestMergeInFlight: Promise<void> | null = null;

function safeNumber(value: unknown): number {
  const num = Number(value);
  return Number.isFinite(num) ? num : 0;
}

function toMoney(amount: number, currency = DEFAULT_CURRENCY): Money {
  return { amount: amount.toFixed(2), currency };
}

function clampQty(value: unknown): number {
  const qty = Math.trunc(safeNumber(value));
  if (qty < 1) return 1;
  if (qty > 10) return 10;
  return qty;
}

function normalizeSku(product: CartProductInput): string {
  return String(
    product.sku || product.id || product._id || product.slug || product.name || 'ITEM'
  )
    .trim()
    .replace(/\s+/g, '-')
    .replace(/[^A-Za-z0-9-_]/g, '')
    .toUpperCase();
}

function productUnitPrice(product: CartProductInput): number {
  return safeNumber(product.unit_price ?? product.unitPrice ?? product.price ?? 0);
}

function readGuestItems(): GuestCartItem[] {
  if (typeof window === 'undefined') {
    return [];
  }
  try {
    const raw = window.localStorage.getItem(GUEST_CART_STORAGE_KEY);
    if (!raw) return [];
    const parsed = JSON.parse(raw);
    if (!Array.isArray(parsed)) return [];
    return parsed as GuestCartItem[];
  } catch {
    return [];
  }
}

function writeGuestItems(items: GuestCartItem[]): void {
  if (typeof window === 'undefined') {
    return;
  }
  window.localStorage.setItem(GUEST_CART_STORAGE_KEY, JSON.stringify(items));
}

function clearGuestItemsStorage(): void {
  if (typeof window === 'undefined') {
    return;
  }
  window.localStorage.removeItem(GUEST_CART_STORAGE_KEY);
}

function publishGuestCartUpdate(): void {
  if (typeof window === 'undefined') {
    return;
  }
  window.dispatchEvent(new Event(GUEST_CART_UPDATED_EVENT));
}

function buildGuestCart(items: GuestCartItem[]): GuestCartSnapshot {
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

export const useCart = () => {
  const dispatch = useDispatch<AppDispatch>();
  const isAuthenticated = hasAccessToken();
  const accessToken = getAccessToken();
  const [guestItems, setGuestItems] = useState<GuestCartItem[]>(() => readGuestItems());

  const cart = useSelector(selectCart);
  const items = useSelector(selectCartItems);
  const total = useSelector(selectCartTotal);
  const count = useSelector(selectItemsCount);
  const status = useSelector(selectCartStatus);
  const error = useSelector(selectCartError);
  const cartId = useSelector(selectCartId);

  const isLoading = status === 'loading';
  const guestCart = useMemo(() => buildGuestCart(guestItems), [guestItems]);

  useEffect(() => {
    if (!isAuthenticated) {
      return;
    }
    if (status === 'idle') {
      dispatch(fetchCart());
    }
  }, [isAuthenticated, status, dispatch]);

  useEffect(() => {
    if (typeof window === 'undefined') {
      return;
    }

    const notify = () => setGuestItems(readGuestItems());
    const onStorage = (event: StorageEvent) => {
      if (event.key === GUEST_CART_STORAGE_KEY) {
        notify();
      }
    };

    window.addEventListener(GUEST_CART_UPDATED_EVENT, notify);
    window.addEventListener('storage', onStorage);
    return () => {
      window.removeEventListener(GUEST_CART_UPDATED_EVENT, notify);
      window.removeEventListener('storage', onStorage);
    };
  }, []);

  useEffect(() => {
    if (!isAuthenticated || !accessToken || guestItems.length === 0) {
      return;
    }
    if (guestMergeInFlight) {
      return;
    }

    guestMergeInFlight = (async () => {
      const snapshot = readGuestItems();
      await mergeGuestCartIntoBackend({
        guestItems: snapshot,
        addBackendItem: async (payload) => {
          await dispatch(addToCart(payload)).unwrap();
        },
        refreshBackendCart: async () => {
          await dispatch(fetchCart()).unwrap();
        },
        clearGuestCartStorage: clearGuestItemsStorage,
        notifyGuestCartUpdated: publishGuestCartUpdate,
        onSuccess: () => {
          pushGlobalToast('Carrito invitado fusionado con tu cuenta.', 'success');
        },
        onError: () => {
          pushGlobalToast('No se pudo fusionar el carrito invitado.', 'error');
        },
      });
      guestMergeInFlight = null;
    })();
  }, [accessToken, dispatch, guestItems.length, isAuthenticated]);

  const addItem = useCallback((product: CartProductInput, qtyOrOptions: AddItemInput = 1) => {
    const options: AddItemOptions =
      typeof qtyOrOptions === 'number' ? { qty: qtyOrOptions } : qtyOrOptions || {};

    const mergedMetadata = {
      ...(product.metadata || {}),
      ...(options.metadata || {}),
      ...(options.size ? { size: options.size } : {}),
      ...(options.color ? { color: options.color } : {}),
      ...(product.image ? { image: product.image } : {}),
      ...(Array.isArray(product.images) && product.images.length > 0
        ? { images: product.images }
        : {}),
      ...(Array.isArray(product.sizes) && product.sizes.length > 0
        ? { available_sizes: product.sizes }
        : {}),
      ...(Array.isArray(product.colors) && product.colors.length > 0
        ? { available_colors: product.colors }
        : {}),
    };
    const metadata =
      Object.keys(mergedMetadata).length > 0 ? mergedMetadata : undefined;

    if (!isAuthenticated) {
      const sku = normalizeSku(product);
      const qty = clampQty(options.qty || 1);
      const unitPrice = productUnitPrice(product);
      const size = options.size || 'nosize';
      const color = options.color || 'nocolor';
      const itemId = `${sku}__${size}__${color}`;
      const current = readGuestItems();
      const existingIndex = current.findIndex((item) => item.id === itemId);
      let next: GuestCartItem[];
      if (existingIndex >= 0) {
        next = [...current];
        const existing = next[existingIndex];
        const nextQty = clampQty(existing.qty + qty);
        const lineTotal = nextQty * unitPrice;
        next[existingIndex] = {
          ...existing,
          qty: nextQty,
          unit_price: toMoney(unitPrice),
          subtotal: toMoney(lineTotal),
          total: toMoney(lineTotal),
        };
      } else {
        const lineTotal = qty * unitPrice;
        next = [
          ...current,
          {
            id: itemId,
            sku,
            name: String(product.name || sku),
            qty,
            unit_price: toMoney(unitPrice),
            subtotal: toMoney(lineTotal),
            total: toMoney(lineTotal),
            metadata,
          },
        ];
      }

      writeGuestItems(next);
      publishGuestCartUpdate();
      return Promise.resolve(buildGuestCart(next));
    }

    const fallbackSku = String(
      product.sku || product.id || product._id || product.slug || product.name || 'ITEM'
    );
    return dispatch(
      addToCart({
        sku: fallbackSku,
        name: product.name || fallbackSku,
        qty: Number(options.qty || 1),
        unitPrice: product.unit_price ?? product.unitPrice ?? product.price ?? 0,
        productId: product._id || product.id,
        metadata,
      })
    ).unwrap();
  }, [dispatch, isAuthenticated]);

  const updateQuantity = useCallback((itemId: string, qty: number) => {
    if (!isAuthenticated) {
      const current = readGuestItems();
      if (qty <= 0) {
        const next = current.filter((item) => item.id !== itemId);
        writeGuestItems(next);
        publishGuestCartUpdate();
        return Promise.resolve(buildGuestCart(next));
      }

      const safeQty = clampQty(qty);
      const next = current.map((item) => {
        if (item.id !== itemId) return item;
        const unitPrice = safeNumber(item.unit_price.amount);
        const lineTotal = safeQty * unitPrice;
        return {
          ...item,
          qty: safeQty,
          subtotal: toMoney(lineTotal),
          total: toMoney(lineTotal),
        };
      });
      writeGuestItems(next);
      publishGuestCartUpdate();
      return Promise.resolve(buildGuestCart(next));
    }
    return dispatch(updateCartItem({ itemId, qty })).unwrap();
  }, [dispatch, isAuthenticated]);

  const removeItem = useCallback((itemId: string) => {
    if (!isAuthenticated) {
      const current = readGuestItems();
      const next = current.filter((item) => item.id !== itemId);
      writeGuestItems(next);
      publishGuestCartUpdate();
      return Promise.resolve(buildGuestCart(next));
    }
    return dispatch(removeCartItem(itemId)).unwrap();
  }, [dispatch, isAuthenticated]);

  const refreshCart = useCallback(() => {
    if (!isAuthenticated) {
      return Promise.resolve(buildGuestCart(readGuestItems()));
    }
    return dispatch(fetchCart()).unwrap();
  }, [dispatch, isAuthenticated]);

  const calculatePrices = useCallback(() => {
    if (!isAuthenticated) {
      return Promise.resolve(buildGuestCart(readGuestItems()));
    }
    return dispatch(calculateCartPrices()).unwrap();
  }, [dispatch, isAuthenticated]);

  const checkout = useCallback(() => {
    if (!isAuthenticated) {
      return Promise.resolve({
        ...buildGuestCart(readGuestItems()),
        id: `GUEST-${Date.now()}`,
        status: 'checked_out',
      });
    }
    return dispatch(checkoutCart()).unwrap();
  }, [dispatch, isAuthenticated]);

  const clearCart = useCallback(() => {
    if (!isAuthenticated) {
      clearGuestItemsStorage();
      publishGuestCartUpdate();
      return Promise.resolve(buildGuestCart([]));
    }
    return dispatch(clearCartData()).unwrap();
  }, [dispatch, isAuthenticated]);

  const resolvedCart = isAuthenticated ? cart : guestCart;
  const resolvedItems = isAuthenticated ? items : guestCart.items;
  const resolvedTotal = isAuthenticated ? total : guestCart.grand_total;
  const resolvedCount = isAuthenticated ? count : guestCart.items_count;
  const resolvedStatus = isAuthenticated ? status : 'guest';
  const resolvedError = isAuthenticated ? error : null;
  const resolvedCartId = isAuthenticated ? cartId : 'guest';
  const resolvedLoading = isAuthenticated ? isLoading : false;

  return {
    cart: resolvedCart,
    cartId: resolvedCartId,
    items: resolvedItems,
    total: resolvedTotal,
    count: resolvedCount,
    isLoading: resolvedLoading,
    error: resolvedError,
    status: resolvedStatus,
    addItem,
    updateQuantity,
    updateQty: updateQuantity,
    removeItem,
    refreshCart,
    calculatePrices,
    checkout,
    clearCart,
    clear: clearCart,
  };
};
