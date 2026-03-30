import { Heart, ShoppingBag } from 'lucide-react';
import { Link } from 'react-router-dom';
import { useProductCard } from '../../../app/hooks';
import { formatCurrency } from '../../../shared/utils';
import Reveal from '../../../shared/ui/Reveal';
import {
  buildProductHref,
  PRODUCT_CARD_DESCRIPTION,
} from './helpers';
import type { ProductCardItem, ProductCardProps } from './types';

type ProductCardMediaProps = {
  product: ProductCardItem;
  isSaved: boolean;
  wishlistKey: string;
  onToggleWishlist: () => void;
};

const ProductCardMedia = ({
  product,
  isSaved,
  wishlistKey,
  onToggleWishlist,
}: ProductCardMediaProps) => (
  <div className="relative overflow-hidden bg-[#eee2d5]">
    <Link to={buildProductHref(product.slug)} className="block">
      <img
        src={product.image || '/placeholder.svg'}
        alt={product.name || 'Producto'}
        className="h-72 w-full object-cover transition duration-700 ease-out group-hover:scale-[1.08]"
      />
    </Link>

    <div className="absolute left-4 top-4 flex flex-wrap gap-2">
      <span className="badge-pill badge-pill-light">Nuevo</span>
      {product.category ? <span className="badge-pill badge-pill-dark">{product.category}</span> : null}
    </div>

    <button
      type="button"
      onClick={onToggleWishlist}
      className="icon-button icon-button-ghost absolute right-4 top-4 inline-flex h-11 w-11 items-center justify-center rounded-full border border-white/70 bg-white/92 text-[#171717] shadow-sm"
      aria-label={isSaved ? 'Quitar de favoritos' : 'Guardar en favoritos'}
      data-wishlist-key={wishlistKey}
    >
      <Heart className={`h-5 w-5 ${isSaved ? 'fill-current text-[#171717]' : ''}`} />
    </button>
  </div>
);

type ProductCardContentProps = {
  product: ProductCardItem;
  onAdd: () => void;
};

const ProductCardContent = ({ product, onAdd }: ProductCardContentProps) => (
  <div className="flex flex-1 flex-col gap-3 p-5">
    <div className="space-y-2">
      <p className="text-xs font-semibold uppercase tracking-[0.22em] text-slate-500">
        {product.brand || 'NOVA'}
      </p>
      <Link to={buildProductHref(product.slug)} className="block">
        <h3 className="font-serif text-2xl leading-none text-ink">
          {product.name || 'Producto'}
        </h3>
      </Link>
      <p className="text-sm leading-6 text-slate-600">{PRODUCT_CARD_DESCRIPTION}</p>
    </div>

    <div className="mt-auto space-y-4">
      <div className="flex items-end justify-between gap-3">
        <p className="text-2xl font-semibold text-ink">
          {formatCurrency(Number(product.price || 0))}
        </p>
        <p className="text-xs uppercase tracking-[0.18em] text-slate-500">Envio rapido</p>
      </div>

      <div className="flex gap-2">
        <Link to={buildProductHref(product.slug)} className="btn btn-secondary flex-1">
          Ver producto
        </Link>
        <button type="button" onClick={onAdd} className="btn btn-primary flex-1">
          <ShoppingBag className="mr-2 h-4 w-4" />
          Agregar
        </button>
      </div>
    </div>
  </div>
);

const ProductCard = ({ product, delayMs = 0 }: ProductCardProps) => {
  const { isSaved, wishlistKey, handleAdd, handleToggleWishlist } = useProductCard(product);

  return (
    <Reveal
      as="article"
      variant="scale"
      delay={delayMs}
      className="group card-spotlight flex h-full flex-col overflow-hidden rounded-[2rem] border border-[#e5ddd2] bg-white shadow-sm transition duration-500 hover:-translate-y-1 hover:shadow-luxe"
    >
      <ProductCardMedia
        product={product}
        isSaved={isSaved}
        wishlistKey={wishlistKey}
        onToggleWishlist={handleToggleWishlist}
      />
      <ProductCardContent product={product} onAdd={handleAdd} />
    </Reveal>
  );
};

export default ProductCard;

