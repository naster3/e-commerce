import { Search } from 'lucide-react';
import { useSearchParams } from 'react-router-dom';
import { useCart, useCatalog } from '../../app/hooks';
import SectionHeading from '../../components/SectionHeading';
import CatalogFiltersBar from '../../components/storefront/catalog/CatalogFiltersBar';
import CatalogResults from '../../components/storefront/catalog/CatalogResults';

export default function ShopPage() {
  const { count } = useCart();
  const [searchParams, setSearchParams] = useSearchParams();
  const {
    status,
    products,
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
    filteredProducts,
    visibleProducts,
    canLoadMore,
    loadProducts,
    setShowFilters,
    updateFilter,
    clearFilters,
    loadMore,
  } = useCatalog();

  const handleSearchChange = (value: string) => {
    const nextParams = new URLSearchParams(searchParams);

    if (value.trim()) {
      nextParams.set('q', value);
    } else {
      nextParams.delete('q');
    }

    setSearchParams(nextParams);
  };

  return (
    <div className="container-shell space-y-8 py-8 md:space-y-10 md:py-10">
      <section className="hero-panel p-6 md:p-8">
        <div className="grid gap-8 lg:grid-cols-[1fr_0.78fr] lg:items-end">
          <div className="space-y-5">
            <SectionHeading
              eyebrow="Commerce / Shop"
              title="La tienda privada ya no se siente como un panel separado."
              description="Aqui sigues comprando dentro del mismo lenguaje visual de storefront, pero con acceso directo al carrito autenticado y a tus flujos internos."
            />
          </div>

          <div className="rounded-[1.75rem] border border-[#e5ddd2] bg-[#171717] p-6 text-white">
            <p className="eyebrow text-white/55">Commerce</p>
            <div className="mt-5 grid grid-cols-2 gap-3">
              <div className="rounded-[1.25rem] bg-white/6 p-4">
                <p className="text-3xl font-semibold">{products.length}</p>
                <p className="mt-1 text-xs uppercase tracking-[0.18em] text-white/60">
                  Productos
                </p>
              </div>
              <div className="rounded-[1.25rem] bg-white/6 p-4">
                <p className="text-3xl font-semibold">{categories.length || 0}</p>
                <p className="mt-1 text-xs uppercase tracking-[0.18em] text-white/60">
                  Categorias
                </p>
              </div>
            </div>
            <p className="mt-4 text-sm text-white/68">
              Compra, agrega y revisa inventario sin cambiar de atmosfera visual.
            </p>
          </div>
        </div>
      </section>

      <section className="surface space-y-5 p-5 md:p-6">
        <div className="space-y-1">
          <p className="eyebrow">Busqueda y filtros</p>
          <h2 className="text-2xl font-semibold text-ink">Refina la vista privada.</h2>
        </div>

        <label className="relative block">
          <Search className="absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-slate-400" />
          <input
            type="text"
            value={searchTerm}
            onChange={(event) => handleSearchChange(event.target.value)}
            placeholder="Buscar productos..."
            className="input pl-10"
          />
        </label>
      </section>

      <CatalogFiltersBar
        filters={filters}
        showFilters={showFilters}
        renderFilterPanel={renderFilterPanel}
        categories={categories}
        colors={colors}
        sizes={sizes}
        hasPriceRangeError={hasPriceRangeError}
        activeChips={activeChips}
        searchTerm={searchTerm}
        filterPanelRef={filterPanelRef}
        onToggleFilters={() => setShowFilters((value) => !value)}
        onUpdateFilter={updateFilter}
        onClearFilters={clearFilters}
      />

      <CatalogResults
        status={status}
        totalResults={filteredProducts.length}
        visibleProducts={visibleProducts}
        canLoadMore={canLoadMore}
        onLoadMore={loadMore}
        onRetry={loadProducts}
        ctaHref="/commerce/cart"
        ctaLabel={`Ver carrito (${count})`}
      />
    </div>
  );
}
