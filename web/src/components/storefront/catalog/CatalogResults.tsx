import CatalogResultsGrid from './CatalogResultsGrid';
import CatalogResultsHeader from './CatalogResultsHeader';
import { CatalogLoadingGrid, CatalogMessageState } from './CatalogStatePanels';
import type { CatalogProduct, CatalogStatus } from './types';

type CatalogResultsProps = {
  status: CatalogStatus;
  totalResults: number;
  visibleProducts: CatalogProduct[];
  canLoadMore: boolean;
  onLoadMore: () => void;
  onRetry: () => void;
  ctaHref?: string;
  ctaLabel?: string;
};

const CatalogResults = ({
  status,
  totalResults,
  visibleProducts,
  canLoadMore,
  onLoadMore,
  onRetry,
  ctaHref,
  ctaLabel,
}: CatalogResultsProps) => (
  <>
    <CatalogResultsHeader
      status={status}
      totalResults={totalResults}
      ctaHref={ctaHref}
      ctaLabel={ctaLabel}
    />

    {status === 'loading' ? <CatalogLoadingGrid /> : null}

    {status === 'error' ? (
      <CatalogMessageState
        message="No se pudo cargar el catalogo en este momento."
        actionLabel="Reintentar"
        onAction={onRetry}
      />
    ) : null}

    {status === 'ready' && totalResults === 0 ? (
      <CatalogMessageState message="No hay productos con estos filtros. Ajusta la seleccion y vuelve a intentar." />
    ) : null}

    {status === 'ready' && visibleProducts.length > 0 ? (
      <CatalogResultsGrid
        products={visibleProducts}
        canLoadMore={canLoadMore}
        onLoadMore={onLoadMore}
      />
    ) : null}
  </>
);

export default CatalogResults;
