import { formatCurrency } from '../../../shared/utils';
import type { ProductDetailItem } from './types';

type ProductStickyBarProps = {
  product: ProductDetailItem;
  quantity: number;
  onAdd: () => void;
};

const ProductStickyBar = ({ product, quantity, onAdd }: ProductStickyBarProps) => (
  <div className="floating-sheet fixed inset-x-0 bottom-0 z-20 border-t border-[#d8cdc0] bg-white/95 p-3 backdrop-blur md:hidden">
    <div className="container-shell flex items-center gap-3 px-0">
      <div>
        <p className="text-xs uppercase tracking-[0.16em] text-slate-500">Total</p>
        <p className="text-lg font-bold text-ink">
          {formatCurrency(Number(product.price || 0) * quantity)}
        </p>
      </div>
      <button type="button" onClick={onAdd} className="btn btn-primary ml-auto">
        Agregar
      </button>
    </div>
  </div>
);

export default ProductStickyBar;

