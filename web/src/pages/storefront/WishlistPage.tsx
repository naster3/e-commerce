import { useEffect, useMemo, useState } from 'react';
import { Link } from 'react-router-dom';
import { useWishlist } from '../../app/hooks/useWishlist';
import ProductCard from '../../components/storefront/product-card';
import SectionHeading from '../../components/SectionHeading';
import type { WishlistProduct, WishlistStatus } from '../../components/storefront/wishlist/types';
import productService from '../../shared/services/productService';

const WishlistPage = () => {
  const { items, clear } = useWishlist();
  const [products, setProducts] = useState<WishlistProduct[]>([]);
  const [status, setStatus] = useState<WishlistStatus>('loading');

  useEffect(() => {
    let active = true;

    const load = async () => {
      if (!items.length) {
        setProducts([]);
        setStatus('ready');
        return;
      }

      try {
        setStatus('loading');
        const data = await productService.getProducts({ limit: 200 });
        if (!active) return;

        const catalog = Array.isArray(data) ? (data as WishlistProduct[]) : [];
        const selected = catalog.filter((product) =>
          items.includes(String(product.slug || product._id || product.id || ''))
        );
        setProducts(selected);
        setStatus('ready');
      } catch {
        if (!active) return;
        setStatus('error');
      }
    };

    void load();

    return () => {
      active = false;
    };
  }, [items]);

  const empty = useMemo(
    () => status === 'ready' && products.length === 0,
    [products.length, status]
  );

  return (
    <div className="container-shell space-y-8 py-8 md:space-y-10 md:py-12">
      <SectionHeading
        eyebrow="Wishlist"
        title="Tus favoritos, listos para volver cuando quieras."
        description="Guarda prendas clave, compara estilos con calma y regresa cuando estes listo para comprar."
        ctaLabel="Ir al catalogo"
        ctaHref="/catalogo"
      />

      {status === 'loading' ? (
        <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 xl:grid-cols-4">
          {Array.from({ length: 4 }).map((_, index) => (
            <div key={index} className="h-[360px] animate-pulse rounded-[2rem] bg-slate-200" />
          ))}
        </div>
      ) : null}

      {status === 'error' ? (
        <section className="hero-panel p-8 text-center">
          <p className="text-lg text-slate-600">No pudimos cargar tus favoritos ahora mismo.</p>
        </section>
      ) : null}

      {empty ? (
        <section className="hero-panel p-8 text-center">
          <p className="eyebrow">Sin guardados</p>
          <h2 className="mt-4 font-serif text-4xl text-ink">Aun no has guardado piezas favoritas.</h2>
          <p className="mx-auto mt-4 max-w-xl text-slate-600">
            Usa el icono del corazon en cualquier producto para crear tu shortlist de compra.
          </p>
          <Link to="/catalogo" className="btn btn-primary mt-6">
            Explorar catalogo
          </Link>
        </section>
      ) : null}

      {products.length > 0 ? (
        <section className="space-y-5">
          <div className="flex flex-wrap items-center justify-between gap-3">
            <p className="text-sm uppercase tracking-[0.18em] text-slate-500">
              {products.length} productos guardados
            </p>
            <button type="button" className="btn btn-secondary" onClick={clear}>
              Vaciar favoritos
            </button>
          </div>
          <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 xl:grid-cols-4">
            {products.map((product) => (
              <ProductCard key={product._id} product={product} />
            ))}
          </div>
        </section>
      ) : null}
    </div>
  );
};

export default WishlistPage;
