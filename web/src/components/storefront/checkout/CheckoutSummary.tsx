import { ShieldCheck, Truck } from 'lucide-react';
import { formatCurrency } from '../../../shared/utils';
import type { CheckoutLineItem } from './types';

type CheckoutSummaryProps = {
  checkoutItems: CheckoutLineItem[];
  grandTotal: number;
  shipping: number;
  status: 'idle' | 'loading' | 'error';
  subtotal: number;
  tax: number;
};

const CheckoutSummary = ({
  checkoutItems,
  grandTotal,
  shipping,
  status,
  subtotal,
  tax,
}: CheckoutSummaryProps) => {
  return (
    <>
      <aside className="space-y-4 md:sticky md:top-28 md:h-fit">
        <section className="rounded-[2rem] border border-[#e5ddd2] bg-white p-5 shadow-sm">
          <h2 className="text-xl font-semibold text-ink">Resumen final</h2>
          <div className="mt-4 space-y-3 border-b border-[#efe6da] pb-4 text-sm text-slate-600">
            {checkoutItems.map((item) => (
              <div key={item.key} className="flex justify-between gap-4">
                <span>
                  {item.name} x{item.qty}
                </span>
                <span>{formatCurrency(item.price * item.qty)}</span>
              </div>
            ))}
          </div>
          <div className="mt-4 space-y-2 text-sm">
            <div className="flex justify-between text-slate-600">
              <span>Subtotal</span>
              <span>{formatCurrency(subtotal)}</span>
            </div>
            <div className="flex justify-between text-slate-600">
              <span>Impuestos</span>
              <span>{formatCurrency(tax)}</span>
            </div>
            <div className="flex justify-between text-slate-600">
              <span>Envio</span>
              <span>{shipping === 0 ? 'Gratis' : formatCurrency(shipping)}</span>
            </div>
            <div className="flex justify-between pt-2 text-lg font-semibold text-ink">
              <span>Total final</span>
              <span>{formatCurrency(grandTotal)}</span>
            </div>
          </div>
        </section>

        <section className="grid gap-3">
          <article className="trust-card">
            <Truck className="h-5 w-5 text-[#171717]" />
            <h3 className="mt-3 text-base font-semibold text-ink">Entrega clara</h3>
            <p className="mt-2 text-sm text-slate-600">
              Confirmamos tiempos y costos antes de completar el pedido.
            </p>
          </article>
          <article className="trust-card">
            <ShieldCheck className="h-5 w-5 text-[#171717]" />
            <h3 className="mt-3 text-base font-semibold text-ink">Pago seguro</h3>
            <p className="mt-2 text-sm text-slate-600">
              Flujo simple, soporte visible y menos friccion al momento de pagar.
            </p>
          </article>
        </section>
      </aside>

      <div className="floating-sheet fixed inset-x-4 bottom-4 z-30 rounded-[1.6rem] border border-[#e5ddd2] bg-white/96 p-4 shadow-[0_24px_48px_rgba(24,18,12,0.16)] backdrop-blur md:hidden">
        <div className="flex items-end justify-between gap-4">
          <div>
            <p className="text-xs font-semibold uppercase tracking-[0.16em] text-slate-500">
              Total final
            </p>
            <p className="mt-1 text-2xl font-semibold text-ink">{formatCurrency(grandTotal)}</p>
          </div>
          <button type="submit" form="checkout-form" className="btn btn-primary" disabled={status === 'loading'}>
            {status === 'loading' ? 'Procesando...' : 'Pagar'}
          </button>
        </div>
      </div>
    </>
  );
};

export default CheckoutSummary;

