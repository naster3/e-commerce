import OrderStatusPill from './OrderStatusPill';
import { formatOrderDate, formatOrderMoney } from '../../../shared/utils';

type OrderCardModel = {
  id: string;
  status: string;
  customer: { name: string; email: string };
  createdAt: string;
  total: number;
  currency: string;
  trackingNumber?: string;
};

type OrderCardProps = {
  order: OrderCardModel;
  onClick?: (orderId: string) => void;
};

export default function OrderCard({ order, onClick }: OrderCardProps) {
  return (
    <button
      type="button"
      onClick={() => onClick?.(order.id)}
      className="group block w-full text-left"
    >
      <article className="overflow-hidden rounded-[1.5rem] border border-white/70 bg-white/88 p-5 shadow-card transition duration-300 hover:-translate-y-0.5 hover:border-[#171717]/10 hover:shadow-[0_22px_44px_rgba(45,30,18,0.12)] md:p-6">
        <div className="grid gap-6 lg:grid-cols-[1fr_auto] lg:items-center">
          <div className="space-y-4">
            <div className="flex flex-wrap items-center gap-3">
              <p className="eyebrow text-[#7a6d61]">Orden</p>
              <p className="text-base font-semibold text-ink">{order.id}</p>
              <OrderStatusPill status={order.status} />
            </div>

            <div className="grid gap-3 text-sm text-slate-600 md:grid-cols-3">
              <div>
                <p className="eyebrow text-[0.65rem] text-[#85796d]">Cliente</p>
                <p className="mt-1 font-medium text-ink">{order.customer.name}</p>
              </div>
              <div>
                <p className="eyebrow text-[0.65rem] text-[#85796d]">Correo</p>
                <p className="mt-1 break-all font-medium text-ink">{order.customer.email}</p>
              </div>
              <div>
                <p className="eyebrow text-[0.65rem] text-[#85796d]">Creada</p>
                <p className="mt-1 font-medium text-ink">{formatOrderDate(order.createdAt)}</p>
              </div>
            </div>

            {order.trackingNumber ? (
              <p className="text-sm text-slate-500">
                Tracking <span className="font-medium text-ink">{order.trackingNumber}</span>
              </p>
            ) : null}
          </div>

          <div className="rounded-[1.35rem] border border-[#ece3d7] bg-[#fbf7f0] px-5 py-4 lg:min-w-[220px]">
            <p className="eyebrow text-[0.65rem] text-[#85796d]">Total de la orden</p>
            <p className="mt-2 text-2xl font-semibold text-ink">
              {formatOrderMoney(order.total, order.currency)}
            </p>
            <p className="mt-1 text-sm text-slate-500">{order.currency}</p>
            <p className="mt-3 text-xs font-semibold uppercase tracking-[0.18em] text-[#4b443d] transition group-hover:text-black">
              Ver detalle -&gt;
            </p>
          </div>
        </div>
      </article>
    </button>
  );
}
