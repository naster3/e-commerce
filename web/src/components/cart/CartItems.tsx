import { Trash2 } from 'lucide-react';
import QuantityControl from '../QuantityControl';
import { formatCurrency } from '../../shared/utils';
import type { DisplayCartItem } from './types';

type UpsellProduct = {
  _id: string;
  slug: string;
  name: string;
  price: number;
  image: string;
};

type CartItemsProps = {
  items: DisplayCartItem[];
  onAddUpsell: () => void;
  onDecrease: (item: DisplayCartItem) => void;
  onIncrease: (item: DisplayCartItem) => void;
  onRemove: (itemId: string) => void;
  upsell: UpsellProduct;
};

const CartItems = ({ items, onAddUpsell, onDecrease, onIncrease, onRemove, upsell }: CartItemsProps) => {
  return (
    <section className="space-y-4">
      {items.map((item) => (
        <article
          key={item.key}
          className="rounded-[2rem] border border-[#e5ddd2] bg-white p-4 shadow-sm sm:p-5"
        >
          <div className="flex items-start gap-4 sm:items-center sm:gap-5">
            <img
              src={item.image || '/placeholder.svg'}
              alt={item.name}
              className="h-24 w-24 flex-none rounded-[1.35rem] object-cover sm:h-28 sm:w-28"
            />
            <div className="min-w-0 flex-1">
              <h2 className="font-serif text-3xl leading-none text-ink">{item.name}</h2>
              <p className="mt-2 text-sm text-slate-500">
                Talla: {item.size || 'Unica'} | Color: {item.color || 'Unico'}
              </p>
              <p className="mt-3 text-xl font-semibold text-ink">{formatCurrency(item.price)}</p>
            </div>
          </div>
          <div className="mt-4 flex items-center justify-between gap-3">
            <QuantityControl
              value={item.qty}
              onDecrease={() => onDecrease(item)}
              onIncrease={() => onIncrease(item)}
            />
            <button
              type="button"
              onClick={() => onRemove(item.id)}
              className="inline-flex h-11 w-11 items-center justify-center rounded-full border border-[#d8cdc0] text-slate-500 hover:text-danger"
              aria-label="Eliminar producto"
            >
              <Trash2 className="h-4 w-4" />
            </button>
          </div>
        </article>
      ))}

      <section className="rounded-[2rem] border border-[#e5ddd2] bg-white p-5 shadow-sm">
        <h3 className="font-serif text-3xl leading-none text-ink">Completa tu look</h3>
        <p className="mt-2 text-sm text-slate-500">
          Una recomendacion simple para aumentar ticket medio sin romper el flujo.
        </p>
        <div className="mt-4 flex items-center gap-4 rounded-[1.5rem] border border-[#efe6da] bg-[#fbf6ef] p-4">
          <img src={upsell.image} alt={upsell.name} className="h-20 w-20 rounded-[1rem] object-cover" />
          <div className="flex-1">
            <p className="text-sm font-semibold uppercase tracking-[0.16em] text-slate-500">Recomendado</p>
            <p className="mt-1 text-lg font-semibold text-ink">{upsell.name}</p>
            <p className="text-sm text-slate-500">{formatCurrency(upsell.price)}</p>
          </div>
          <button type="button" className="btn btn-secondary" onClick={onAddUpsell}>
            Agregar
          </button>
        </div>
      </section>
    </section>
  );
};

export default CartItems;
