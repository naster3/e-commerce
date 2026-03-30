import type { RefObject } from 'react';
import { SlidersHorizontal, X } from 'lucide-react';
import Reveal from '../../../shared/ui/Reveal';
import { SORT_OPTIONS } from './catalog.config';
import type { ActiveCatalogChip, CatalogFilters } from './types';

type CatalogFiltersBarProps = {
  filters: CatalogFilters;
  showFilters: boolean;
  renderFilterPanel: boolean;
  categories: string[];
  colors: string[];
  sizes: string[];
  hasPriceRangeError: boolean;
  activeChips: ActiveCatalogChip[];
  searchTerm: string;
  filterPanelRef: RefObject<HTMLDivElement | null>;
  onToggleFilters: () => void;
  onUpdateFilter: (key: keyof CatalogFilters, value: string) => void;
  onClearFilters: () => void;
};

const CatalogFiltersBar = ({
  filters,
  showFilters,
  renderFilterPanel,
  categories,
  colors,
  sizes,
  hasPriceRangeError,
  activeChips,
  searchTerm,
  filterPanelRef,
  onToggleFilters,
  onUpdateFilter,
  onClearFilters,
}: CatalogFiltersBarProps) => (
  <Reveal as="section" variant="rise" delay={80} className="space-y-4 rounded-[2rem] border border-[#e5ddd2] bg-white p-4 shadow-sm md:p-6">
    <div className="flex flex-wrap items-center justify-between gap-3">
      <button type="button" className="btn btn-secondary" onClick={onToggleFilters} aria-expanded={showFilters}>
        <SlidersHorizontal className="mr-2 h-4 w-4" />
        Filtros
      </button>
      <div className="flex w-full items-center gap-2 md:w-auto">
        <label htmlFor="sort-by" className="sr-only">
          Ordenar
        </label>
        <select
          id="sort-by"
          value={filters.sort}
          onChange={(event) => onUpdateFilter('sort', event.target.value)}
          className="input md:min-w-[280px]"
        >
          {SORT_OPTIONS.map((option) => (
            <option key={option.value} value={option.value}>
              {option.label}
            </option>
          ))}
        </select>
      </div>
    </div>

    {renderFilterPanel ? (
      <div ref={filterPanelRef} className="filter-panel grid gap-3 md:grid-cols-5">
        <select value={filters.category} onChange={(event) => onUpdateFilter('category', event.target.value)} className="input">
          <option value="">Todas las categorias</option>
          {categories.map((value) => (
            <option key={value} value={value}>
              {value}
            </option>
          ))}
        </select>
        <select value={filters.size} onChange={(event) => onUpdateFilter('size', event.target.value)} className="input">
          <option value="">Todas las tallas</option>
          {sizes.map((value) => (
            <option key={value} value={value}>
              {value}
            </option>
          ))}
        </select>
        <select value={filters.color} onChange={(event) => onUpdateFilter('color', event.target.value)} className="input">
          <option value="">Todos los colores</option>
          {colors.map((value) => (
            <option key={value} value={value}>
              {value}
            </option>
          ))}
        </select>
        <input
          value={filters.minPrice}
          onChange={(event) => onUpdateFilter('minPrice', event.target.value)}
          className="input"
          placeholder="Precio minimo"
          inputMode="numeric"
        />
        <input
          value={filters.maxPrice}
          onChange={(event) => onUpdateFilter('maxPrice', event.target.value)}
          className="input"
          placeholder="Precio maximo"
          inputMode="numeric"
        />
      </div>
    ) : null}

    {hasPriceRangeError ? (
      <p className="text-sm text-danger">Revisa el rango de precio: el minimo no puede ser mayor que el maximo.</p>
    ) : null}

    <div className="flex flex-wrap items-center gap-2">
      {activeChips.map((chip) => (
        <button
          key={chip.key}
          type="button"
          onClick={() => onUpdateFilter(chip.key, '')}
          className="filter-chip inline-flex items-center gap-2 rounded-full border border-[#d8cdc0] bg-[#f8f1e7] px-3 py-2 text-sm font-medium text-[#3f3a35]"
        >
          {chip.label}
          <X className="h-3 w-3" />
        </button>
      ))}
      {activeChips.length > 0 ? (
        <button type="button" onClick={onClearFilters} className="text-sm font-semibold uppercase tracking-[0.16em] text-[#171717]">
          Limpiar filtros
        </button>
      ) : null}
      {searchTerm ? <span className="text-sm text-slate-500">Busqueda activa: "{searchTerm}"</span> : null}
    </div>
  </Reveal>
);

export default CatalogFiltersBar;

