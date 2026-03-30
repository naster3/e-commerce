import ProductCard from '../product-card';
import SectionHeading from '../../SectionHeading';
import type { HomeProduct, HomeStatus } from './types';

type HomeProductShelfProps = {
  eyebrow: string;
  title: string;
  description: string;
  ctaLabel: string;
  ctaHref: string;
  products: HomeProduct[];
  status: HomeStatus;
  onRetry?: () => void;
  showLoadingState?: boolean;
  showErrorState?: boolean;
};

const HomeProductShelf = ({
  eyebrow,
  title,
  description,
  ctaLabel,
  ctaHref,
  products,
  status,
  onRetry,
  showLoadingState = false,
  showErrorState = false,
}: HomeProductShelfProps) => (
  <section className="space-y-5">
    <SectionHeading
      eyebrow={eyebrow}
      title={title}
      description={description}
      ctaLabel={ctaLabel}
      ctaHref={ctaHref}
    />

    {showLoadingState && status === 'loading' ? (
      <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 xl:grid-cols-4">
        {Array.from({ length: 4 }).map((_, index) => (
          <div key={index} className="h-[360px] animate-pulse rounded-[2rem] bg-slate-200" />
        ))}
      </div>
    ) : null}

    {showErrorState && status === 'error' ? (
      <div className="hero-panel p-8 text-center">
        <p className="text-lg text-slate-600">No pudimos cargar los productos destacados.</p>
        {onRetry ? (
          <button type="button" onClick={onRetry} className="btn btn-secondary mt-5">
            Reintentar
          </button>
        ) : null}
      </div>
    ) : null}

    {status === 'ready' && products.length > 0 ? (
      <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 xl:grid-cols-4">
        {products.map((product, index) => (
          <ProductCard key={product._id} product={product} delayMs={index * 90} />
        ))}
      </div>
    ) : null}
  </section>
);

export default HomeProductShelf;

