import { useSelector } from 'react-redux';
import { selectOrderStatuses } from '../../../app/slices/ordersSlice';
import {
  buildOrderStatusLabelsMap,
  ORDER_STATUS_COLOR_CONFIG,
  ORDER_STATUS_LABELS,
  type OrderStatusOption,
} from './orderStatusConfig';

export default function OrderStatusPill({ status }: { status: string }) {
  const statuses = useSelector(selectOrderStatuses) as Array<string | OrderStatusOption>;
  const labelsMap = buildOrderStatusLabelsMap(statuses);

  const config = ORDER_STATUS_COLOR_CONFIG[status as keyof typeof ORDER_STATUS_COLOR_CONFIG] || {
    color: 'bg-[#ebe4d8] text-[#5b4e3d]',
  };

  const label = labelsMap[status] || ORDER_STATUS_LABELS[status] || status;

  return (
    <span
      className={`inline-flex items-center rounded-full border border-white/50 px-3 py-1 text-[0.68rem] font-semibold uppercase tracking-[0.16em] ${config.color}`}
    >
      {label}
    </span>
  );
}
