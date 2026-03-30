import {
  Ban,
  CheckCheck,
  CircleDot,
  CreditCard,
  PackageCheck,
  PackageOpen,
  type LucideIcon,
} from 'lucide-react';

export const ORDER_TIMELINE_EVENT_CONFIG: Record<
  string,
  { label: string; Icon: LucideIcon; color: string }
> = {
  OrderPlaced: {
    label: 'Orden creada',
    Icon: PackageOpen,
    color: 'bg-[#6f5d4a]',
  },
  OrderPaid: {
    label: 'Pago procesado',
    Icon: CreditCard,
    color: 'bg-[#4f6f5c]',
  },
  OrderShipped: {
    label: 'Orden enviada',
    Icon: PackageCheck,
    color: 'bg-[#5d5775]',
  },
  OrderDelivered: {
    label: 'Orden entregada',
    Icon: CheckCheck,
    color: 'bg-[#314a3c]',
  },
  OrderCancelled: {
    label: 'Orden cancelada',
    Icon: Ban,
    color: 'bg-[#8a4840]',
  },
};

export const ORDER_TIMELINE_FALLBACK = {
  label: 'Evento',
  Icon: CircleDot,
  color: 'bg-[#7a6d61]',
};
