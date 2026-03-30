import { useEffect } from 'react';
import type { AppDispatch } from '../../store';
import { addToCart, fetchCart } from '../../slices/cart.slice';
import { pushGlobalToast } from '../../state/uiStore';
import { mergeGuestCartIntoBackend } from '../cartGuestMerge';
import {
  clearGuestItemsStorage,
  publishGuestCartUpdate,
  readGuestItems,
} from './guestCartStorage';

type UseGuestCartMergeParams = {
  accessToken: string | null;
  dispatch: AppDispatch;
  guestItemsLength: number;
  isAuthenticated: boolean;
};

let guestMergeInFlight: Promise<void> | null = null;

export function useGuestCartMerge({
  accessToken,
  dispatch,
  guestItemsLength,
  isAuthenticated,
}: UseGuestCartMergeParams): void {
  useEffect(() => {
    if (!isAuthenticated || !accessToken || guestItemsLength === 0) {
      return;
    }

    if (guestMergeInFlight) {
      return;
    }

    guestMergeInFlight = (async () => {
      try {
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
      } finally {
        guestMergeInFlight = null;
      }
    })();
  }, [accessToken, dispatch, guestItemsLength, isAuthenticated]);
}
