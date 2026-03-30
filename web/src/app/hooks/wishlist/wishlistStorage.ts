const STORAGE_KEY = 'nova_wishlist_v1';
const UPDATE_EVENT = 'nova:wishlist-updated';

export type ProductIdentity = {
  id?: string;
  _id?: string;
  slug?: string;
};

export const readWishlist = (): string[] => {
  if (typeof window === 'undefined') {
    return [];
  }

  try {
    const raw = window.localStorage.getItem(STORAGE_KEY);
    const parsed = raw ? JSON.parse(raw) : [];
    return Array.isArray(parsed) ? parsed.filter((value): value is string => typeof value === 'string') : [];
  } catch {
    return [];
  }
};

export const writeWishlist = (items: string[]) => {
  if (typeof window === 'undefined') {
    return;
  }

  window.localStorage.setItem(STORAGE_KEY, JSON.stringify(items));
  window.dispatchEvent(new Event(UPDATE_EVENT));
};

export const getWishlistKey = (product: ProductIdentity) =>
  String(product.slug || product._id || product.id || '').trim();

export const wishlistStorageConfig = {
  storageKey: STORAGE_KEY,
  updateEvent: UPDATE_EVENT,
};
