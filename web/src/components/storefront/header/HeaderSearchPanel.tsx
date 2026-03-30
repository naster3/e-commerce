import { X } from 'lucide-react';
import HeaderSearch from './HeaderSearch';
import { SEARCH_QUICK_TERMS } from './header.config';

type HeaderSearchPanelProps = {
  panelRef: React.RefObject<HTMLDivElement | null>;
  isDesktopLayout: boolean;
  mobileTop: number;
  activeSearchTerm: string;
  onSearchChange: (value: string) => void;
  onClose: () => void;
};

const HeaderSearchPanel = ({
  panelRef,
  isDesktopLayout,
  mobileTop,
  activeSearchTerm,
  onSearchChange,
  onClose,
}: HeaderSearchPanelProps) => {
  return (
    <div
      ref={panelRef}
      className="search-dropdown-panel fixed inset-x-4 z-50 rounded-[1.4rem] border border-[#dfd2c4] bg-white/97 p-3.5 shadow-[0_28px_70px_rgba(30,23,15,0.18)] backdrop-blur md:absolute md:right-0 md:left-auto md:top-[calc(100%+1.15rem)] md:w-[min(92vw,32rem)] md:rounded-[1.6rem] md:p-4"
      style={isDesktopLayout ? undefined : { top: `${mobileTop}px` }}
    >
      <div className="flex items-center justify-between gap-3">
        <div>
          <p className="eyebrow">Buscar en NOVA</p>
          <p className="mt-1 text-sm text-slate-500">
            Encuentra vestidos, sneakers, outerwear y favoritos de temporada.
          </p>
        </div>
        <button
          type="button"
          className="icon-button inline-flex h-10 w-10 items-center justify-center rounded-full border border-[#e1d6c8] bg-[#fcfaf6] text-[#3f3a35]"
          aria-label="Cerrar buscador"
          onClick={onClose}
        >
          <X className="h-4 w-4" />
        </button>
      </div>

      <div className="mt-4">
        <HeaderSearch value={activeSearchTerm} onChange={onSearchChange} autoFocus />
      </div>

      <div className="mt-4 flex flex-wrap gap-2">
        {SEARCH_QUICK_TERMS.map((term) => (
          <button
            key={term}
            type="button"
            className="filter-chip rounded-full border border-[#d8cdc0] bg-[#fbf6ef] px-3 py-2 text-sm font-medium text-[#3f3a35]"
            onClick={() => onSearchChange(term)}
          >
            {term}
          </button>
        ))}
      </div>
    </div>
  );
};

export default HeaderSearchPanel;
