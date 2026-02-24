
import { useCallback, useEffect, useMemo, useState } from 'react';
import { Link, useOutletContext } from 'react-router-dom';
import { ArrowRight, CreditCard, RotateCcw, ShieldCheck, Truck } from 'lucide-react';
import ProductCard from '../components/ProductCard';
import { sanityClient } from '../lib/sanity.client';
import { getProductsQuery } from '../lib/sanity.queries';

type ProductItem = {
  _id: string;
  name?: string;
  brand?: string;
  category?: string;
  image?: string;
  slug?: string;
};

type HomeOutletContext = {
  searchTerm?: string;
};

const CATEGORIES = [
  { id: 'Mujer', label: 'Mujer', description: 'Looks urbanos y premium' },
  { id: 'Hombre', label: 'Hombre', description: 'Essentials para diario' },
  { id: 'Sneakers', label: 'Sneakers', description: 'Drops exclusivos' },
  { id: 'Accesorios', label: 'Accesorios', description: 'Detalles que elevan' },
];

const TRUST_ITEMS = [
  { icon: Truck, title: 'Envío estimado', description: '24-48h en RD' },
  { icon: RotateCcw, title: 'Devoluciones', description: '30 días sin complicaciones' },
  { icon: ShieldCheck, title: 'Pago seguro', description: 'Cifrado y verificado' },
  { icon: CreditCard, title: 'Cuotas', description: 'Opciones con tarjeta' },
];

const SkeletonCard = () => <div className="h-[300px] animate-pulse rounded-2xl bg-slate-200" />;

const Home = () => {
  const { searchTerm = '' } = useOutletContext<HomeOutletContext>();
  const [products, setProducts] = useState<ProductItem[]>([]);
  const [status, setStatus] = useState('loading');

  const loadProducts = useCallback(async () => {
    try {
      setStatus('loading');
      const data = await sanityClient.fetch(getProductsQuery);
      setProducts(Array.isArray(data) ? (data as ProductItem[]) : []);
      setStatus('ready');
    } catch (error) {
      console.error(error);
      setStatus('error');
    }
  }, []);

  useEffect(() => {
    loadProducts();
  }, [loadProducts]);

  const normalizedSearch = searchTerm.trim().toLowerCase();

  const filteredProducts = useMemo(() => {
    if (!normalizedSearch) return products;
    return products.filter((product: ProductItem) => {
      const name = (product.name || '').toLowerCase();
      const brand = (product.brand || '').toLowerCase();
      const category = (product.category || '').toLowerCase();
      return (
        name.includes(normalizedSearch) ||
        brand.includes(normalizedSearch) ||
        category.includes(normalizedSearch)
      );
    });
  }, [normalizedSearch, products]);

  const offers = useMemo(() => filteredProducts.slice(0, 8), [filteredProducts]);
  const bestSellers = useMemo(() => filteredProducts.slice(0, 4), [filteredProducts]);
  const heroImage = offers[0]?.image || '/placeholder.svg';

  return (
    <div className="container-shell space-y-8 py-8 md:space-y-10 md:py-10">
      <section className="surface overflow-hidden">
        <div className="grid gap-6 p-6 md:grid-cols-2 md:p-10">
          <div className="space-y-4">
            <p className="caption">Nueva temporada</p>
            <h1 className="page-title">Moda premium para moverte con actitud</h1>
            <p className="text-muted">
              Descubre piezas minimalistas, cortes modernos y drops limitados para jóvenes que no
              siguen tendencias, las crean.
            </p>
            <div className="flex flex-wrap gap-3">
              <Link to="/catalogo" className="btn btn-primary">
                Comprar ahora
              </Link>
              <Link to="/catalogo?sort=newest" className="btn btn-secondary">
                Ver novedades
              </Link>
            </div>
          </div>
          <div className="relative overflow-hidden rounded-2xl bg-slate-100">
            <img src={heroImage} alt="Coleccion NOVA" className="h-full w-full object-cover" />
            <span className="absolute left-4 top-4 rounded-full bg-white/90 px-3 py-1 text-sm font-semibold text-ink">
              Hasta 20% OFF
            </span>
          </div>
        </div>
      </section>

      <section className="space-y-4">
        <div className="flex items-end justify-between">
          <div>
            <p className="caption">Categorias</p>
            <h2 className="section-title">Encuentra tu estilo</h2>
          </div>
          <Link to="/catalogo" className="text-sm font-semibold text-primary-600">
            Ver todo
          </Link>
        </div>
        <div className="grid grid-cols-2 gap-4 md:grid-cols-4">
          {CATEGORIES.map((category) => (
            <Link
              key={category.id}
              to={`/catalogo?category=${encodeURIComponent(category.id)}`}
              className="surface p-4 transition hover:-translate-y-0.5 hover:shadow-soft"
            >
              <h3 className="text-lg font-semibold text-ink">{category.label}</h3>
              <p className="mt-2 text-sm text-slate-500">{category.description}</p>
            </Link>
          ))}
        </div>
      </section>

      <section className="space-y-4">
        <div className="flex items-end justify-between">
          <div>
            <p className="caption">Ofertas</p>
            <h2 className="section-title">Carrusel de ofertas</h2>
          </div>
        </div>
        {status === 'loading' && (
          <div className="grid grid-cols-1 gap-4 md:grid-cols-3">
            <SkeletonCard />
            <SkeletonCard />
            <SkeletonCard />
          </div>
        )}
        {status === 'error' && (
          <div className="surface p-6">
            <p className="text-danger">No se pudieron cargar las ofertas. Intenta nuevamente.</p>
            <button type="button" className="btn btn-secondary mt-4" onClick={loadProducts}>
              Reintentar
            </button>
          </div>
        )}
        {status === 'ready' && offers.length === 0 && (
          <div className="surface p-6 text-slate-600">No hay ofertas disponibles por el momento.</div>
        )}
        {status === 'ready' && offers.length > 0 && (
          <div className="flex snap-x gap-4 overflow-x-auto pb-1">
            {offers.map((product) => (
              <article
                key={`offer-${product._id}`}
                className="surface min-w-[280px] snap-start p-4 md:min-w-[320px]"
              >
                <img
                  src={product.image || '/placeholder.svg'}
                  alt={product.name}
                  className="h-44 w-full rounded-xl object-cover"
                />
                <p className="mt-3 text-sm font-medium text-slate-500">{product.brand}</p>
                <h3 className="text-lg font-semibold">{product.name}</h3>
                <Link
                  to={`/product/${product.slug}`}
                  className="mt-4 inline-flex items-center gap-2 text-sm font-semibold text-primary-600"
                >
                  Ver oferta <ArrowRight className="h-4 w-4" />
                </Link>
              </article>
            ))}
          </div>
        )}
      </section>

      <section className="space-y-4">
        <div className="flex items-end justify-between gap-4">
          <div>
            <p className="caption">Top ventas</p>
            <h2 className="section-title">Más vendidos</h2>
          </div>
          <Link to="/catalogo?sort=newest" className="text-sm font-semibold text-primary-600">
            Explorar catálogo
          </Link>
        </div>
        {status === 'loading' && (
          <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-4">
            <SkeletonCard />
            <SkeletonCard />
            <SkeletonCard />
            <SkeletonCard />
          </div>
        )}
        {status === 'ready' && bestSellers.length > 0 && (
          <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-4">
            {bestSellers.map((product) => (
              <ProductCard key={product._id} product={product} />
            ))}
          </div>
        )}
      </section>

      <section className="surface p-6 md:p-8">
        <div className="grid grid-cols-1 gap-5 md:grid-cols-4">
          {TRUST_ITEMS.map((item) => {
            const Icon = item.icon;
            return (
              <article key={item.title} className="rounded-xl border border-line bg-surface p-4">
                <Icon className="h-5 w-5 text-primary-600" />
                <h3 className="mt-3 text-base font-semibold">{item.title}</h3>
                <p className="mt-1 text-sm text-slate-500">{item.description}</p>
              </article>
            );
          })}
        </div>
      </section>
    </div>
  );
};

export default Home;
