import { Heart, Minus, Plus, ShieldCheck, Star, Truck } from 'lucide-react';
import { Link } from 'react-router-dom';
import { formatCurrency } from '../../../shared/utils';
import { buildWhatsAppProductUrl } from '../../../shared/config';
import Reveal from '../../../shared/ui/Reveal';
import { getCompareAtPrice, getStockText } from './helpers';
import type { ProductDetailItem } from './types';

type ProductPurchasePanelProps = {
  product: ProductDetailItem;
  isSaved: boolean;
  selectedColor: string;
  selectedSize: string;
  quantity: number;
  onToggleWishlist: () => void;
  onSelectColor: (value: string) => void;
  onSelectSize: (value: string) => void;
  onDecreaseQty: () => void;
  onIncreaseQty: () => void;
  onAdd: () => void;
};

const ProductPurchasePanel = ({
  product,
  isSaved,
  selectedColor,
  selectedSize,
  quantity,
  onToggleWishlist,
  onSelectColor,
  onSelectSize,
  onDecreaseQty,
  onIncreaseQty,
  onAdd,
}: ProductPurchasePanelProps) => {
  const compareAtPrice = getCompareAtPrice(product.price);
  const stockText = getStockText(product);

  return (
    <Reveal as="div" variant="rise" delay={70} className="space-y-6">
      <div className="space-y-4">
        <p className="eyebrow">{product.brand || 'NOVA'}</p>
        <h1 className="editorial-title !text-[3rem] md:!text-[4.2rem]">{product.name}</h1>
        <div className="flex items-center gap-2 text-sm text-slate-600">
          <div className="flex items-center text-amber-500">
            {Array.from({ length: 5 }).map((_, index) => (
              <Star key={index} className="h-4 w-4 fill-current" />
            ))}
          </div>
          <span>4.9 | 128 compras verificadas</span>
        </div>
      </div>

      <div className="rounded-[2rem] border border-[#e5ddd2] bg-white p-6 shadow-sm">
        <div className="flex flex-wrap items-end justify-between gap-4">
          <div>
            <div className="flex items-end gap-3">
              <p className="text-4xl font-semibold text-ink">
                {formatCurrency(Number(product.price || 0))}
              </p>
              <p className="text-base text-slate-400 line-through">
                {formatCurrency(compareAtPrice)}
              </p>
            </div>
            <p className="mt-2 text-sm font-semibold text-success">{stockText}</p>
          </div>
          <button
            type="button"
            onClick={onToggleWishlist}
            className={`filter-chip inline-flex items-center gap-2 rounded-full border border-[#d8cdc0] px-4 py-2 text-sm font-semibold text-[#3f3a35] ${isSaved ? 'filter-chip-active' : 'bg-white'
              }`}
          >
            <Heart className={`h-4 w-4 ${isSaved ? 'fill-current text-[#171717]' : ''}`} />
            {isSaved ? 'Guardado' : 'Guardar'}
          </button>
        </div>

        <div className="mt-6 space-y-5">
          {Array.isArray(product.colors) && product.colors.length > 0 ? (
            <div className="space-y-2">
              <p className="text-sm font-semibold uppercase tracking-[0.16em] text-slate-500">
                Color
              </p>
              <div className="flex flex-wrap gap-2">
                {product.colors.map((color) => (
                  <button
                    key={String(color)}
                    type="button"
                    onClick={() => onSelectColor(String(color))}
                    className={`filter-chip rounded-full border px-4 py-2 text-sm ${selectedColor === String(color)
                      ? 'filter-chip-active'
                      : 'border-[#d8cdc0] bg-white text-ink'
                      }`}
                  >
                    {String(color)}
                  </button>
                ))}
              </div>
            </div>
          ) : null}

          {Array.isArray(product.sizes) && product.sizes.length > 0 ? (
            <div className="space-y-2">
              <div className="flex items-center justify-between gap-3">
                <p className="text-sm font-semibold uppercase tracking-[0.16em] text-slate-500">
                  Talla
                </p>
                <Link to="/guia-de-tallas" className="text-sm font-semibold text-[#171717]">
                  Ver guia de tallas
                </Link>
              </div>
              <div className="flex flex-wrap gap-2">
                {product.sizes.map((size) => (
                  <button
                    key={String(size)}
                    type="button"
                    onClick={() => onSelectSize(String(size))}
                    className={`filter-chip rounded-full border px-4 py-2 text-sm ${selectedSize === String(size)
                      ? 'filter-chip-active'
                      : 'border-[#d8cdc0] bg-white text-ink'
                      }`}
                  >
                    {String(size)}
                  </button>
                ))}
              </div>
            </div>
          ) : null}

          <div className="flex flex-wrap items-center gap-3">
            <div className="quantity-shell inline-flex items-center rounded-full border border-[#d8cdc0] bg-[#f8f1e7]">
              <button
                type="button"
                className="quantity-button rounded-l-full p-3"
                onClick={onDecreaseQty}
                aria-label="Reducir cantidad"
              >
                <Minus className="h-4 w-4" />
              </button>
              <span className="min-w-10 text-center text-base font-semibold">{quantity}</span>
              <button
                type="button"
                className="quantity-button rounded-r-full p-3"
                onClick={onIncreaseQty}
                aria-label="Aumentar cantidad"
              >
                <Plus className="h-4 w-4" />
              </button>
            </div>

            <button type="button" onClick={onAdd} className="btn btn-primary flex-1">
              Agregar al carrito
            </button>
            <a
              href={buildWhatsAppProductUrl(product.name || 'este producto', product.slug)}
              target="_blank"
              rel="noreferrer"
              className="btn btn-secondary flex-1"
            >
              Pedir por WhatsApp
            </a>
          </div>
        </div>
      </div>

      <div className="grid gap-3 md:grid-cols-2">
        <div className="trust-card card-spotlight">
          <Truck className="h-5 w-5 text-[#171717]" />
          <h3 className="mt-3 text-base font-semibold text-ink">Envios y seguimiento</h3>
          <p className="mt-2 text-sm text-slate-600">
            Llega entre 24 y 72 horas habiles, con tiempos claros antes de pagar.
          </p>
        </div>
        <div className="trust-card card-spotlight">
          <ShieldCheck className="h-5 w-5 text-[#171717]" />
          <h3 className="mt-3 text-base font-semibold text-ink">Compra con confianza</h3>
          <p className="mt-2 text-sm text-slate-600">
            Cambios simples, soporte por WhatsApp y politicas visibles para reducir riesgo.
          </p>
        </div>
      </div>
    </Reveal>
  );
};

export default ProductPurchasePanel;

