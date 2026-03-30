import { Link } from 'react-router-dom';
import type { CatalogStatus } from './types';

type CatalogResultsHeaderProps = {
  status: CatalogStatus;
  totalResults: number;
  ctaHref?: string;
  ctaLabel?: string;
};

const CatalogResultsHeader = ({
  status,
  totalResults,
  ctaHref = '/favoritos',
  ctaLabel = 'Ver favoritos',
}: CatalogResultsHeaderProps) => (
  <div className="flex flex-wrap items-center justify-between gap-3">
    <p className="text-sm uppercase tracking-[0.18em] text-slate-500">
      {status === 'loading' ? 'Cargando catalogo...' : `${totalResults} resultados`}
    </p>
    <Link to={ctaHref} className="text-sm font-semibold uppercase tracking-[0.16em] text-[#171717]">
      {ctaLabel}
    </Link>
  </div>
);

export default CatalogResultsHeader;
