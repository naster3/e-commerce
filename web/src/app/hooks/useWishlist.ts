import { useCallback, useEffect, useMemo, useState } from 'react';
import {
  getWishlistKey,
  readWishlist,
  wishlistStorageConfig,
  writeWishlist,
  type ProductIdentity,
} from './wishlist/wishlistStorage';

export const useWishlist = () => {
  const [items, setItems] = useState<string[]>(() => readWishlist());

  useEffect(() => {
    if (typeof window === 'undefined') {
      return;
    }

    const sync = () => setItems(readWishlist());
    const onStorage = (event: StorageEvent) => {
      if (event.key === wishlistStorageConfig.storageKey) {
        sync();
      }
    };

    window.addEventListener(wishlistStorageConfig.updateEvent, sync);
    window.addEventListener('storage', onStorage);

    return () => {
      window.removeEventListener(wishlistStorageConfig.updateEvent, sync);
      window.removeEventListener('storage', onStorage);
    };
  }, []);

  const has = useCallback(
    (product: ProductIdentity) => {
      const key = getWishlistKey(product);
      return Boolean(key) && items.includes(key);
    },
    [items]
  );

  const toggle = useCallback(
    (product: ProductIdentity) => {
      const key = getWishlistKey(product);
      if (!key) return;

      const next = items.includes(key) ? items.filter((item) => item !== key) : [...items, key];
      writeWishlist(next);
      setItems(next);
    },
    [items]
  );

  const clear = useCallback(() => {
    writeWishlist([]);
    setItems([]);
  }, []);

  return useMemo(
    () => ({
      items,
      count: items.length,
      has,
      toggle,
      clear,
    }),
    [clear, has, items, toggle]
  );
};

export { getWishlistKey };
