import { ShieldCheck, Truck } from 'lucide-react';
import { Link } from 'react-router-dom';
import { formatCurrency } from '../../shared/utils';

type CartSummaryProps = {
  checkoutPath: string;
  grandTotal: number;
  onClear: () => void;
  shipping: number;
  shopPath: string;
  subtotal: number;
  tax: number;
};

const CartSummary = ({
  checkoutPath,
  grandTotal,
  onClear,
  shipping,
  shopPath,
  subtotal,
  tax,
}: CartSummaryProps) => {
  return (
    <>
      <aside className="space-y-4 md:sticky md:top-28 md:h-fit">
        <section className="rounded-[2rem] border border-[#e5ddd2] bg-white p-5 shadow-sm">
          <h2 className="text-xl font-semibold text-ink">Resumen</h2>
          <div className="mt-5 space-y-2 border-t border-[#efe6da] pt-4 text-sm">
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
            <div className="flex justify-between pt-2 text-base font-semibold text-ink">
              <span>Total</span>
              <span>{formatCurrency(grandTotal)}</span>
            </div>
          </div>

          <Link to={checkoutPath} className="btn btn-primary mt-5 w-full">
            Ir a pagar
          </Link>
          <Link to={shopPath} className="btn btn-secondary mt-3 w-full">
            Seguir comprando
          </Link>
          <button type="button" onClick={onClear} className="btn btn-secondary mt-3 w-full">
            Vaciar carrito
          </button>
        </section>

        <section className="grid gap-3">
          <article className="trust-card">
            <Truck className="h-5 w-5 text-[#171717]" />
            <h3 className="mt-3 text-base font-semibold text-ink">Envio claro</h3>
            <p className="mt-2 text-sm text-slate-600">
              Costos visibles antes de pagar y tiempos realistas para no generar friccion.
            </p>
          </article>
          <article className="trust-card">
            <ShieldCheck className="h-5 w-5 text-[#171717]" />
            <h3 className="mt-3 text-base font-semibold text-ink">Checkout confiable</h3>
            <p className="mt-2 text-sm text-slate-600">
              Pagos seguros, soporte por WhatsApp y politicas visibles para dar tranquilidad.
            </p>
          </article>
        </section>
      </aside>

      <div className="floating-sheet fixed inset-x-4 bottom-4 z-30 rounded-[1.6rem] border border-[#e5ddd2] bg-white/96 p-4 shadow-[0_24px_48px_rgba(24,18,12,0.16)] backdrop-blur md:hidden">
        <div className="flex items-end justify-between gap-4">
          <div>
            <p className="text-xs font-semibold uppercase tracking-[0.16em] text-slate-500">Total</p>
            <p className="mt-1 text-2xl font-semibold text-ink">{formatCurrency(grandTotal)}</p>
          </div>
          <Link to={checkoutPath} className="btn btn-primary">
            Ir a pagar
          </Link>
        </div>
      </div>
    </>
  );
};

export default CartSummary;
