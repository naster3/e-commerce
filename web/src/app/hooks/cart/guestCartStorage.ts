import type { GuestCartItem } from './guestCartTypes';

export const GUEST_CART_STORAGE_KEY = 'naster_guest_cart_v1';
export const GUEST_CART_UPDATED_EVENT = 'naster:guest-cart-updated';

export function readGuestItems(): GuestCartItem[] {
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

export function writeGuestItems(items: GuestCartItem[]): void {
  if (typeof window === 'undefined') {
    return;
  }

  window.localStorage.setItem(GUEST_CART_STORAGE_KEY, JSON.stringify(items));
}

export function clearGuestItemsStorage(): void {
  if (typeof window === 'undefined') {
    return;
  }

  window.localStorage.removeItem(GUEST_CART_STORAGE_KEY);
}

export function publishGuestCartUpdate(): void {
  if (typeof window === 'undefined') {
    return;
  }

  window.dispatchEvent(new Event(GUEST_CART_UPDATED_EVENT));
}
