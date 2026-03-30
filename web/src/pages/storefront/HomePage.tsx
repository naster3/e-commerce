import { useCallback, useEffect, useMemo, useState } from 'react';
import { HeroSection } from '../../components/storefront/hero';
import TrustBar from '../../components/storefront/trust-bar';
import HomeCategorySpotlights from '../../components/storefront/home/HomeCategorySpotlights';
import HomeConversionSection from '../../components/storefront/home/HomeConversionSection';
import HomeProductShelf from '../../components/storefront/home/HomeProductShelf';
import { HOME_TRUST_ITEMS } from '../../components/storefront/home/home.content';
import type { HomeProduct, HomeStatus } from '../../components/storefront/home/types';
import productService from '../../shared/services/productService';

const HomePage = () => {
  const [products, setProducts] = useState<HomeProduct[]>([]);
  const [status, setStatus] = useState<HomeStatus>('loading');

  const loadProducts = useCallback(async () => {
    try {
      setStatus('loading');
      const data = await productService.getProducts({ limit: 100 });
      setProducts(Array.isArray(data) ? (data as HomeProduct[]) : []);
      setStatus('ready');
    } catch {
      setStatus('error');
    }
  }, []);

  useEffect(() => {
    void loadProducts();
  }, [loadProducts]);

  const featured = useMemo(() => products.slice(0, 4), [products]);
  const newArrivals = useMemo(() => products.slice(4, 8), [products]);
  const heroPrimary = featured[0]?.image || '/images/fashion/hero-woman-neutral.jpg';
  const heroSecondary = featured[1]?.image || '/images/fashion/menswear-studio.jpg';

  return (
    <div className="container-shell space-y-12 py-8 md:space-y-16 md:py-12">
      <HeroSection heroPrimary={heroPrimary} heroSecondary={heroSecondary} />

      <TrustBar items={HOME_TRUST_ITEMS} />

      <HomeCategorySpotlights />

      <HomeProductShelf
        eyebrow="Best sellers"
        title="Las piezas que mejor convierten por una razon."
        description="Productos con buena lectura visual, combinacion facil y salida rapida. El tipo de inventario que ayuda a vender mas con menos friccion."
        ctaLabel="Ver catalogo"
        ctaHref="/catalogo"
        products={featured}
        status={status}
        onRetry={loadProducts}
        showLoadingState
        showErrorState
      />

      <HomeConversionSection />

      <HomeProductShelf
        eyebrow="Fresh arrivals"
        title="Nuevos ingresos para repetir visita y elevar retencion."
        description="Un bloque simple de novedades ayuda a que el cliente tenga razon para volver, especialmente en una marca de ropa que vive de colecciones y drops."
        ctaLabel="Ver todo"
        ctaHref="/catalogo?sort=newest"
        products={newArrivals}
        status={status}
      />
    </div>
  );
};

export default HomePage;
