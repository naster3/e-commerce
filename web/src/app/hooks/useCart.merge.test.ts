import { describe, expect, it, vi } from 'vitest';
import { mergeGuestCartIntoBackend, type GuestCartItem } from './cartGuestMerge';

const makeGuestItem = (overrides: Partial<GuestCartItem> = {}): GuestCartItem => ({
  id: 'sku-1__nosize__nocolor',
  sku: 'SKU-1',
  name: 'Producto 1',
  qty: 2,
  unit_price: { amount: '15.50', currency: 'DOP' },
  subtotal: { amount: '31.00', currency: 'DOP' },
  total: { amount: '31.00', currency: 'DOP' },
  ...overrides,
});

describe('mergeGuestCartIntoBackend', () => {
  it('merges guest items, refreshes backend and clears guest storage', async () => {
    const addBackendItem = vi.fn(async () => undefined);
    const refreshBackendCart = vi.fn(async () => undefined);
    const clearGuestCartStorage = vi.fn();
    const notifyGuestCartUpdated = vi.fn();
    const onSuccess = vi.fn();
    const onError = vi.fn();

    await mergeGuestCartIntoBackend({
      guestItems: [makeGuestItem(), makeGuestItem({ id: 'sku-2', sku: 'SKU-2', qty: 1 })],
      addBackendItem,
      refreshBackendCart,
      clearGuestCartStorage,
      notifyGuestCartUpdated,
      onSuccess,
      onError,
    });

    expect(addBackendItem).toHaveBeenCalledTimes(2);
    expect(addBackendItem).toHaveBeenNthCalledWith(
      1,
      expect.objectContaining({
        sku: 'SKU-1',
        name: 'Producto 1',
        qty: 2,
        unitPrice: 15.5,
      })
    );
    expect(refreshBackendCart).toHaveBeenCalledTimes(1);
    expect(clearGuestCartStorage).toHaveBeenCalledTimes(1);
    expect(notifyGuestCartUpdated).toHaveBeenCalledTimes(1);
    expect(onSuccess).toHaveBeenCalledTimes(1);
    expect(onError).not.toHaveBeenCalled();
  });

  it('does nothing when guest cart is empty', async () => {
    const addBackendItem = vi.fn(async () => undefined);
    const refreshBackendCart = vi.fn(async () => undefined);
    const clearGuestCartStorage = vi.fn();
    const notifyGuestCartUpdated = vi.fn();

    await mergeGuestCartIntoBackend({
      guestItems: [],
      addBackendItem,
      refreshBackendCart,
      clearGuestCartStorage,
      notifyGuestCartUpdated,
    });

    expect(addBackendItem).not.toHaveBeenCalled();
    expect(refreshBackendCart).not.toHaveBeenCalled();
    expect(clearGuestCartStorage).not.toHaveBeenCalled();
    expect(notifyGuestCartUpdated).not.toHaveBeenCalled();
  });

  it('calls onError and avoids cleanup when backend add fails', async () => {
    const addBackendItem = vi.fn(async () => {
      throw new Error('backend failed');
    });
    const refreshBackendCart = vi.fn(async () => undefined);
    const clearGuestCartStorage = vi.fn();
    const notifyGuestCartUpdated = vi.fn();
    const onSuccess = vi.fn();
    const onError = vi.fn();

    await mergeGuestCartIntoBackend({
      guestItems: [makeGuestItem()],
      addBackendItem,
      refreshBackendCart,
      clearGuestCartStorage,
      notifyGuestCartUpdated,
      onSuccess,
      onError,
    });

    expect(addBackendItem).toHaveBeenCalledTimes(1);
    expect(refreshBackendCart).not.toHaveBeenCalled();
    expect(clearGuestCartStorage).not.toHaveBeenCalled();
    expect(notifyGuestCartUpdated).not.toHaveBeenCalled();
    expect(onSuccess).not.toHaveBeenCalled();
    expect(onError).toHaveBeenCalledTimes(1);
  });
});
