
import { useSelector } from 'react-redux';
import { selectOrderStatuses } from '../../app/slices/ordersSlice';

const STATUS_COLOR_CONFIG = {
  CREATED: {
    color: 'bg-gray-100 text-gray-800',
  },
  PENDING_PAYMENT: {
    color: 'bg-yellow-100 text-yellow-800',
  },
  PAID: {
    color: 'bg-blue-100 text-blue-800',
  },
  FULFILLMENT_IN_PROGRESS: {
    color: 'bg-purple-100 text-purple-800',
  },
  SHIPPED: {
    color: 'bg-indigo-100 text-indigo-800',
  },
  CANCELLED: {
    color: 'bg-red-100 text-red-800',
  },
};

const FALLBACK_LABELS: Record<string, string> = {
  CREATED: 'Creada',
  PENDING_PAYMENT: 'Pendiente de pago',
  PAID: 'Pagada',
  FULFILLMENT_IN_PROGRESS: 'En preparacion',
  SHIPPED: 'Enviada',
  CANCELLED: 'Cancelada',
};

type OrderStatusOption = { value: string; label?: string };

export default function OrderStatusPill({ status }: { status: string }) {
  const statuses = useSelector(selectOrderStatuses) as Array<string | OrderStatusOption>;
  const normalizedStatuses = (statuses || []).map((statusEntry) =>
    typeof statusEntry === 'string'
      ? { value: statusEntry, label: FALLBACK_LABELS[statusEntry] || statusEntry }
      : statusEntry
  );
  const labelsMap = normalizedStatuses.reduce<Record<string, string>>((acc, item) => {
    acc[item.value] = item.label || item.value;
    return acc;
  }, {});

  const config = STATUS_COLOR_CONFIG[status as keyof typeof STATUS_COLOR_CONFIG] || {
    color: 'bg-gray-100 text-gray-800',
  };

  const label = labelsMap[status] || FALLBACK_LABELS[status] || status;

  return (
    <span
      className={`inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium ${config.color}`}
    >
      {label}
    </span>
  );
}
