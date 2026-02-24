
import { Link } from 'react-router-dom';
import { formatCurrency } from '../lib/money';
import { useCart } from '../app/hooks/useCart';

type ProductCardItem = {
  id?: string;
  _id?: string;
  slug?: string;
  name?: string;
  brand?: string;
  category?: string;
  price?: number | string;
  image?: string;
  images?: Array<string | { asset?: { url?: string }; url?: string }>;
  sizes?: string[];
  colors?: string[];
};

type ProductCardProps = {
  product: ProductCardItem;
};

const ProductCard = ({ product }: ProductCardProps) => {
  const { addItem } = useCart();

  const handleAdd = () => {
    const normalizedImages = (product.images || [])
      .map((image) =>
        typeof image === 'string' ? image : image?.asset?.url || image?.url || ''
      )
      .filter(Boolean);

    const payload = {
      id: product.id || product._id,
      _id: product._id || product.id,
      slug: product.slug,
      name: product.name,
      price: Number(product.price || 0),
      image: product.image,
      images: normalizedImages,
      sizes: product.sizes,
      colors: product.colors,
    };

    addItem(payload, { qty: 1 });
  };

  return (
    <article className="surface flex h-full flex-col overflow-hidden">
      <Link to={`/product/${product.slug}`} className="block bg-slate-100">
        <img
          src={product.image || '/placeholder.svg'}
          alt={product.name || 'Producto'}
          className="h-56 w-full object-cover"
        />
      </Link>
      <div className="flex flex-1 flex-col gap-2 p-4">
        <div>
          <p className="text-xs uppercase tracking-[0.14em] text-slate-400">{product.brand || 'Marca'}</p>
          <h3 className="text-lg font-semibold text-ink">{product.name || 'Producto'}</h3>
          <p className="text-sm text-slate-500">{product.category || 'General'}</p>
        </div>
        <p className="text-xl font-semibold text-ink">{formatCurrency(Number(product.price || 0))}</p>
        <div className="mt-auto flex gap-2 pt-2">
          <Link
            to={`/product/${product.slug}`}
            className="btn btn-secondary btn-sm flex-1"
          >
            Ver detalles
          </Link>
          <button
            type="button"
            onClick={handleAdd}
            className="btn btn-primary btn-sm flex-1"
          >
            Agregar
          </button>
        </div>
      </div>
    </article>
  );
};

export default ProductCard;
