
import { useEffect, useMemo, useState } from 'react';
import { Link } from 'react-router-dom';
import { Search } from 'lucide-react';
import { useCart } from '../app/hooks/useCart';
import { useCategories, useProducts } from '../app/hooks/useProducts';
import { getProductImageUrl } from '../app/utils/imageHelper';

type ShopProduct = {
  _id?: string;
  id?: string;
  slug?: string;
  name?: string;
  brand?: string;
  category?: string;
  price?: number;
  sku?: string;
};

type ApiLikeError = {
  message?: string;
  response?: { data?: { message?: string; error?: string } };
};

export default function CommerceShopPage() {
  const { count, addItem, isLoading: cartLoading } = useCart();
  const { categories } = useCategories();
  const { products, isLoading, error, updateFilters, refetch } = useProducts();

  const [searchTerm, setSearchTerm] = useState('');
  const [selectedCategory, setSelectedCategory] = useState('Todos');
  const [sortOrder, setSortOrder] = useState('name_asc');
  const [message, setMessage] = useState('');

  useEffect(() => {
    updateFilters({
      category: selectedCategory === 'Todos' ? undefined : selectedCategory,
      sort: sortOrder,
    });
  }, [selectedCategory, sortOrder, updateFilters]);

  const displayProducts = useMemo(() => {
    if (!searchTerm.trim()) return products;
    const normalized = searchTerm.trim().toLowerCase();
    return products.filter((product: ShopProduct) => {
      const name = String(product.name || '').toLowerCase();
      const brand = String(product.brand || '').toLowerCase();
      const category = String(product.category || '').toLowerCase();
      return (
        name.includes(normalized) || brand.includes(normalized) || category.includes(normalized)
      );
    });
  }, [products, searchTerm]);

  const handleAddToCart = async (product: ShopProduct) => {
    try {
      await addItem(
        {
          id: product.id || product._id || product.slug,
          _id: product._id || product.id,
          name: product.name,
          price: product.price,
          sku: product.sku,
        },
        1
      );
      setMessage(`"${product.name}" agregado al carrito`);
      setTimeout(() => setMessage(''), 1800);
    } catch (err: unknown) {
      const parsedError = err as ApiLikeError;
      const backendMessage =
        parsedError.response?.data?.message || parsedError.response?.data?.error || parsedError.message;
      setMessage(backendMessage || 'No se pudo agregar el producto');
      setTimeout(() => setMessage(''), 2500);
    }
  };

  return (
    <div className="min-h-screen bg-gray-50">
      <section className="container mx-auto px-4 py-8">
        <div className="mb-6 flex flex-wrap items-center justify-between gap-3">
          <div>
            <h1 className="text-2xl font-bold text-slate-900">Tienda</h1>
            <p className="text-sm text-slate-600">Catálogo conectado al monolito modular</p>
          </div>
          <Link to="/commerce/cart" className="btn btn-primary">
            Ver carrito ({count})
          </Link>
        </div>

        <div className="mb-6 grid gap-3 md:grid-cols-[1fr_auto_auto]">
          <label className="relative block">
            <Search className="absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-slate-400" />
            <input
              type="text"
              value={searchTerm}
              onChange={(e) => setSearchTerm(e.target.value)}
              placeholder="Buscar productos..."
              className="input pl-10"
            />
          </label>

          <select
            value={selectedCategory}
            onChange={(e) => setSelectedCategory(e.target.value)}
            className="input md:min-w-[220px]"
          >
            {(categories || ['Todos']).map((category) => (
              <option key={category} value={category}>
                {category}
              </option>
            ))}
          </select>

          <select
            value={sortOrder}
            onChange={(e) => setSortOrder(e.target.value)}
            className="input md:min-w-[220px]"
          >
            <option value="name_asc">Nombre A-Z</option>
            <option value="name_desc">Nombre Z-A</option>
            <option value="price_asc">Precio: menor a mayor</option>
            <option value="price_desc">Precio: mayor a menor</option>
            <option value="rating_desc">Mejor valorados</option>
          </select>
        </div>

        {message && (
          <div className="mb-4 rounded-lg border border-slate-200 bg-white px-4 py-3 text-sm text-slate-700">
            {message}
          </div>
        )}

        {error && (
          <div className="mb-4 rounded-lg border border-red-200 bg-red-50 px-4 py-3 text-red-700">
            <p className="text-sm">No se pudieron cargar productos.</p>
            <button type="button" className="mt-2 text-sm font-semibold underline" onClick={() => void refetch()}>
              Reintentar
            </button>
          </div>
        )}

        {(isLoading || cartLoading) && displayProducts.length === 0 ? (
          <div className="py-12 text-center text-slate-500">Cargando catálogo...</div>
        ) : displayProducts.length === 0 ? (
          <div className="rounded-lg border border-slate-200 bg-white px-4 py-10 text-center text-slate-600">
            No hay productos para los filtros actuales.
          </div>
        ) : (
          <div className="grid grid-cols-1 gap-4 md:grid-cols-2 xl:grid-cols-4">
            {displayProducts.map((product: ShopProduct) => (
              <article key={product._id || product.id} className="rounded-xl border border-slate-200 bg-white p-4">
                <img
                  src={getProductImageUrl(product, { width: 480, height: 320 }) || '/placeholder.svg'}
                  alt={product.name}
                  className="h-44 w-full rounded-lg object-cover"
                />
                <p className="mt-3 text-xs uppercase tracking-wide text-slate-500">{product.brand || 'N/A'}</p>
                <h3 className="mt-1 text-base font-semibold text-slate-900">{product.name}</h3>
                <p className="mt-1 text-sm text-slate-500">{product.category || 'Sin categoria'}</p>
                <p className="mt-3 text-lg font-bold text-blue-700">${Number(product.price || 0).toFixed(2)}</p>
                <button
                  type="button"
                  onClick={() => handleAddToCart(product)}
                  className="btn btn-primary mt-3 w-full"
                >
                  Agregar al carrito
                </button>
              </article>
            ))}
          </div>
        )}
      </section>
    </div>
  );
}
