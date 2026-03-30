import type { CartApiItem } from './types';

type CommerceCheckoutSummaryProps = {
  cartId: string | null | undefined;
  currency: string;
  grandTotal: number;
  items: CartApiItem[];
};

const toNumber = (value: unknown) => {
  const num = Number(value);
  return Number.isFinite(num) ? num : 0;
};

const CommerceCheckoutSummary = ({
  cartId,
  currency,
  grandTotal,
  items,
}: CommerceCheckoutSummaryProps) => {
  return (
    <aside className="surface h-fit p-6 md:p-7">
      <p className="eyebrow">Resumen</p>
      <h2 className="mt-2 text-2xl font-semibold text-ink">Lo que va dentro de la orden.</h2>
      <p className="mt-1 text-sm text-slate-500">Carrito: {cartId || 'N/A'}</p>
      <div className="mt-4 space-y-3">
        {items.map((item, index) => (
          <div
            key={item.id || `${item.sku || 'item'}-${index}`}
            className="rounded-[1.15rem] border border-[#eee4d8] bg-[#fbf7f0] p-4 text-sm"
          >
            <div className="flex items-start justify-between gap-3">
              <div>
                <p className="font-medium text-ink">{item.name || 'Item'}</p>
                <p className="mt-1 text-slate-500">x{Number(item.qty || 1)}</p>
              </div>
              <p className="font-semibold text-ink">
                {currency}{' '}
                {toNumber(
                  item.subtotal && typeof item.subtotal === 'object'
                    ? item.subtotal.amount
                    : item.subtotal
                ).toFixed(2)}
              </p>
            </div>
          </div>
        ))}
      </div>
      <div className="mt-5 border-t border-line pt-4">
        <p className="flex items-center justify-between text-base font-semibold text-ink">
          <span>Total</span>
          <span>
            {currency} {grandTotal.toFixed(2)}
          </span>
        </p>
      </div>
    </aside>
  );
};

export default CommerceCheckoutSummary;
