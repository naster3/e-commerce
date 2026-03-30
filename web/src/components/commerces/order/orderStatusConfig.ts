export const ORDER_STATUS_COLOR_CONFIG = {
  CREATED: {
    color: 'bg-[#ebe4d8] text-[#5b4e3d]',
  },
  PENDING_PAYMENT: {
    color: 'bg-[#f7e7c7] text-[#8a5a0d]',
  },
  PAID: {
    color: 'bg-[#dfece3] text-[#335645]',
  },
  FULFILLMENT_IN_PROGRESS: {
    color: 'bg-[#e8e1f4] text-[#5b4a79]',
  },
  SHIPPED: {
    color: 'bg-[#dfe9f5] text-[#345675]',
  },
  CANCELLED: {
    color: 'bg-[#f4dedb] text-[#8a4840]',
  },
} as const;

export const ORDER_STATUS_LABELS: Record<string, string> = {
  CREATED: 'Creada',
  PENDING_PAYMENT: 'Pendiente de pago',
  PAID: 'Pagada',
  FULFILLMENT_IN_PROGRESS: 'En preparacion',
  SHIPPED: 'Enviada',
  CANCELLED: 'Cancelada',
};

export type OrderStatusOption = { value: string; label?: string };

export const normalizeOrderStatusOptions = (statuses: Array<string | OrderStatusOption>) =>
  (statuses || []).map((statusEntry) =>
    typeof statusEntry === 'string'
      ? { value: statusEntry, label: ORDER_STATUS_LABELS[statusEntry] || statusEntry }
      : {
          value: statusEntry.value,
          label: statusEntry.label || ORDER_STATUS_LABELS[statusEntry.value] || statusEntry.value,
        }
  );

export const buildOrderStatusLabelsMap = (statuses: Array<string | OrderStatusOption>) =>
  normalizeOrderStatusOptions(statuses).reduce<Record<string, string>>((acc, item) => {
    acc[item.value] = item.label || item.value;
    return acc;
  }, {});
