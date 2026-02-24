export type Money = {
  amount: string;
  currency: string;
};

export type GuestCartItem = {
  id: string;
  sku: string;
  name: string;
  qty: number;
  unit_price: Money;
  subtotal: Money;
  total: Money;
  metadata?: Record<string, unknown>;
};

type MergeGuestCartDeps = {
  guestItems: GuestCartItem[];
  addBackendItem: (payload: {
    sku: string;
    name: string;
    qty: number;
    unitPrice: number;
    metadata?: Record<string, unknown>;
  }) => Promise<void>;
  refreshBackendCart: () => Promise<void>;
  clearGuestCartStorage: () => void;
  notifyGuestCartUpdated: () => void;
  onSuccess?: () => void;
  onError?: () => void;
};

const safeNumber = (value: unknown): number => {
  const num = Number(value);
  return Number.isFinite(num) ? num : 0;
};

const clampQty = (value: unknown): number => {
  const qty = Math.trunc(safeNumber(value));
  if (qty < 1) return 1;
  if (qty > 10) return 10;
  return qty;
};

export async function mergeGuestCartIntoBackend({
  guestItems,
  addBackendItem,
  refreshBackendCart,
  clearGuestCartStorage,
  notifyGuestCartUpdated,
  onSuccess,
  onError,
}: MergeGuestCartDeps): Promise<void> {
  if (guestItems.length === 0) {
    return;
  }

  try {
    for (const item of guestItems) {
      const unitPrice = safeNumber(item.unit_price?.amount);
      await addBackendItem({
        sku: String(item.sku || item.id || 'ITEM'),
        name: String(item.name || item.sku || 'Item'),
        qty: clampQty(item.qty),
        unitPrice,
        metadata: item.metadata,
      });
    }

    clearGuestCartStorage();
    notifyGuestCartUpdated();
    await refreshBackendCart();
    onSuccess?.();
  } catch {
    onError?.();
  }
}
