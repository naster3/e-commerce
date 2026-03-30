import { useCatalog } from '../../app/hooks';
import CatalogFiltersBar from '../../components/storefront/catalog/CatalogFiltersBar';
import CatalogHero from '../../components/storefront/catalog/CatalogHero';
import CatalogResults from '../../components/storefront/catalog/CatalogResults';

const CatalogPage = () => {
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

  return (
    <div className="container-shell space-y-8 py-8 md:space-y-10 md:py-12">
      <CatalogHero
        status={status}
        productsCount={products.length}
        categoriesCount={categories.length || 0}
      />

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
      />
    </div>
  );
};

export default CatalogPage;
