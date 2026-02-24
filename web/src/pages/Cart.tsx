import { useMemo } from 'react';
import { Link, useLocation } from 'react-router-dom';
import { Trash2 } from 'lucide-react';
import { useCart } from '../app/hooks/useCart';
import { calculateTotals, formatCurrency } from '../lib/money';
import QuantityControl from '../components/QuantityControl';

const SHIPPING_FEE = 250;
const FREE_SHIPPING_THRESHOLD = 3500;

type MoneyLike =
  | { amount?: string | number; currency?: string }
  | string
  | number
  | null
  | undefined;

type CartApiItem = {
  id?: string;
  sku?: string;
  name?: string;
  qty?: number;
  unit_price?: MoneyLike;
  metadata?: Record<string, unknown>;
};

type DisplayCartItem = {
  key: string;
  id: string;
  name: string;
  qty: number;
  price: number;
  image: string;
  size: string | null;
  color: string | null;
};

const moneyAmount = (value: MoneyLike) => {
  const candidate =
    value && typeof value === 'object' && 'amount' in value ? value.amount : value;
  const num = Number(candidate);
  return Number.isFinite(num) ? num : 0;
};

const Cart = () => {
  const location = useLocation();
  const { items, updateQuantity, removeItem, clearCart, addItem } = useCart();
  const isCommerceRoute = location.pathname.startsWith('/commerce');
  const shopPath = isCommerceRoute ? '/commerce/shop' : '/catalogo';
  const checkoutPath = isCommerceRoute ? '/commerce/checkout' : '/checkout';

  const displayItems = useMemo<DisplayCartItem[]>(() => {
    const source = (Array.isArray(items) ? items : []) as CartApiItem[];
    return source.map((item, index) => {
      const metadata = item.metadata || {};
      const size = typeof metadata.size === 'string' ? metadata.size : null;
      const color = typeof metadata.color === 'string' ? metadata.color : null;
      const image = typeof metadata.image === 'string' ? metadata.image : '/placeholder.svg';
      const id = String(item.id || item.sku || `item-${index}`);
      return {
        key: id,
        id,
        name: String(item.name || item.sku || 'Producto'),
        qty: Math.max(1, Number(item.qty || 1)),
        price: moneyAmount(item.unit_price),
        image,
        size,
        color,
      };
    });
  }, [items]);

  const totals = useMemo(() => {
    const base = calculateTotals(displayItems);
    const shipping = base.subtotal >= FREE_SHIPPING_THRESHOLD || base.subtotal === 0 ? 0 : SHIPPING_FEE;
    return {
      ...base,
      shipping,
      grandTotal: base.total + shipping,
      missingForFreeShipping: Math.max(0, FREE_SHIPPING_THRESHOLD - base.subtotal),
    };
  }, [displayItems]);

  const upsell = {
    _id: 'upsell-jacket',
    slug: 'nova-light-jacket',
    name: 'NOVA Light Jacket',
    price: 2190,
    image: '/placeholder.svg',
  };

  if (displayItems.length === 0) {
    return (
      <div className="container-shell py-10">
        <section className="surface p-8 text-center">
          <h1 className="page-title">Tu carrito esta vacio</h1>
          <p className="mt-3 text-slate-500">Agrega productos para continuar con tu compra.</p>
          <Link to={shopPath} className="btn btn-primary mt-6">
            Ir al catalogo
          </Link>
        </section>
      </div>
    );
  }

  return (
    <div className="container-shell space-y-6 py-8 md:space-y-8">
      <header className="flex flex-wrap items-end justify-between gap-3">
        <div>
          <h1 className="page-title">Carrito</h1>
          <p className="text-slate-500">Revisa tu pedido antes de pagar.</p>
        </div>
        <button type="button" onClick={() => void clearCart()} className="btn btn-secondary">
          Vaciar carrito
        </button>
      </header>

      <div className="grid gap-6 lg:grid-cols-[1.2fr_0.8fr]">
        <section className="space-y-4">
          {displayItems.map((item) => (
            <article
              key={item.key}
              className="surface flex flex-col gap-4 p-4 sm:flex-row sm:items-center md:p-5"
            >
              <img src={item.image || '/placeholder.svg'} alt={item.name} className="h-24 w-24 rounded-xl object-cover" />
              <div className="flex-1">
                <h2 className="text-lg font-semibold text-ink">{item.name}</h2>
                <p className="text-sm text-slate-500">
                  Talla: {item.size || 'Unica'} · Color: {item.color || 'Unico'}
                </p>
                <p className="mt-1 text-base font-semibold text-ink">{formatCurrency(item.price)}</p>
              </div>
              <div className="flex items-center gap-3">
                <QuantityControl
                  value={item.qty}
                  onDecrease={() => void updateQuantity(item.id, Math.max(1, item.qty - 1))}
                  onIncrease={() => void updateQuantity(item.id, Math.min(10, item.qty + 1))}
                />
                <button
                  type="button"
                  onClick={() => void removeItem(item.id)}
                  className="inline-flex h-10 w-10 items-center justify-center rounded-lg border border-line text-slate-500 hover:text-danger"
                  aria-label="Eliminar producto"
                >
                  <Trash2 className="h-4 w-4" />
                </button>
              </div>
            </article>
          ))}

          <section className="surface p-5">
            <h3 className="text-lg font-semibold text-ink">Completa tu look</h3>
            <p className="mt-1 text-sm text-slate-500">Recomendado para combinar con tu carrito.</p>
            <div className="mt-4 flex items-center gap-4 rounded-xl border border-line p-3">
              <img src={upsell.image} alt={upsell.name} className="h-16 w-16 rounded-lg object-cover" />
              <div className="flex-1">
                <p className="text-sm font-semibold">{upsell.name}</p>
                <p className="text-sm text-slate-500">{formatCurrency(upsell.price)}</p>
              </div>
              <button
                type="button"
                className="btn btn-secondary btn-sm"
                onClick={() => void addItem(upsell, { qty: 1 })}
              >
                Agregar
              </button>
            </div>
          </section>
        </section>

        <aside className="surface h-fit p-5 md:sticky md:top-28">
          <h2 className="text-xl font-semibold text-ink">Resumen</h2>
          {totals.missingForFreeShipping > 0 ? (
            <p className="mt-2 text-sm text-slate-500">
              Te faltan {formatCurrency(totals.missingForFreeShipping)} para envio gratis.
            </p>
          ) : (
            <p className="mt-2 text-sm text-success">Tienes envio gratis.</p>
          )}

          <div className="mt-5 space-y-2 border-t border-line pt-4 text-sm">
            <div className="flex justify-between text-slate-600">
              <span>Subtotal</span>
              <span>{formatCurrency(totals.subtotal)}</span>
            </div>
            <div className="flex justify-between text-slate-600">
              <span>Impuestos</span>
              <span>{formatCurrency(totals.tax)}</span>
            </div>
            <div className="flex justify-between text-slate-600">
              <span>Envio</span>
              <span>{totals.shipping === 0 ? 'Gratis' : formatCurrency(totals.shipping)}</span>
            </div>
            <div className="flex justify-between pt-2 text-base font-semibold text-ink">
              <span>Total</span>
              <span>{formatCurrency(totals.grandTotal)}</span>
            </div>
          </div>

          <Link to={checkoutPath} className="btn btn-primary mt-5 w-full">
            Ir a pagar
          </Link>
          <Link to={shopPath} className="btn btn-secondary mt-3 w-full">
            Seguir comprando
          </Link>
        </aside>
      </div>
    </div>
  );
};

export default Cart;
