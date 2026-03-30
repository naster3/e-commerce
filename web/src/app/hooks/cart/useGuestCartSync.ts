import { useEffect } from 'react';
import type { Dispatch, SetStateAction } from 'react';
import {
  GUEST_CART_STORAGE_KEY,
  GUEST_CART_UPDATED_EVENT,
  readGuestItems,
} from './guestCartStorage';
import type { GuestCartItem } from './guestCartTypes';

type UseGuestCartSyncParams = {
  setGuestItems: Dispatch<SetStateAction<GuestCartItem[]>>;
};

export function useGuestCartSync({ setGuestItems }: UseGuestCartSyncParams): void {
  useEffect(() => {
    if (typeof window === 'undefined') {
      return;
    }

    const sync = () => setGuestItems(readGuestItems());
    const onStorage = (event: StorageEvent) => {
      if (event.key === GUEST_CART_STORAGE_KEY) {
        sync();
      }
    };

    window.addEventListener(GUEST_CART_UPDATED_EVENT, sync);
    window.addEventListener('storage', onStorage);

    return () => {
      window.removeEventListener(GUEST_CART_UPDATED_EVENT, sync);
      window.removeEventListener('storage', onStorage);
    };
  }, [setGuestItems]);
}
