import type { ActiveCatalogChip, CatalogFilters, CatalogProduct } from './types';

export function getCatalogFilterOptions(products: CatalogProduct[]) {
  const categories = Array.from(new Set(products.map((product) => product.category || ''))).filter(
    Boolean
  );

  const colors = Array.from(
    new Set(
      products
        .flatMap((product) => product.colors || [])
        .map((value) => String(value))
        .filter(Boolean)
    )
  );

  const sizes = Array.from(
    new Set(
      products
        .flatMap((product) => product.sizes || [])
        .map((value) => String(value))
        .filter(Boolean)
    )
  );

  return { categories, colors, sizes };
}

export function getPriceRangeError(filters: CatalogFilters) {
  const minPrice = filters.minPrice ? Number(filters.minPrice) : null;
  const maxPrice = filters.maxPrice ? Number(filters.maxPrice) : null;

  return {
    minPrice,
    maxPrice,
    hasPriceRangeError:
      minPrice !== null && maxPrice !== null && Number.isFinite(minPrice) && Number.isFinite(maxPrice)
        ? minPrice > maxPrice
        : false,
  };
}

export function getFilteredCatalogProducts({
  products,
  filters,
  searchTerm,
  minPrice,
  maxPrice,
  hasPriceRangeError,
}: {
  products: CatalogProduct[];
  filters: CatalogFilters;
  searchTerm: string;
  minPrice: number | null;
  maxPrice: number | null;
  hasPriceRangeError: boolean;
}) {
  if (hasPriceRangeError) return [];

  const normalizedSearch = searchTerm.trim().toLowerCase();

  let result = products.filter((product) => {
    const matchesSearch =
      !normalizedSearch ||
      String(product.name || '')
        .toLowerCase()
        .includes(normalizedSearch) ||
      String(product.brand || '')
        .toLowerCase()
        .includes(normalizedSearch);
    const matchesCategory = !filters.category || product.category === filters.category;
    const matchesColor =
      !filters.color ||
      (Array.isArray(product.colors) &&
        product.colors.some(
          (color) => String(color).toLowerCase() === filters.color.toLowerCase()
        ));
    const matchesSize =
      !filters.size ||
      (Array.isArray(product.sizes) &&
        product.sizes.some((size) => String(size).toLowerCase() === filters.size.toLowerCase()));
    const matchesPrice =
      (minPrice === null || Number(product.price) >= minPrice) &&
      (maxPrice === null || Number(product.price) <= maxPrice);

    return matchesSearch && matchesCategory && matchesColor && matchesSize && matchesPrice;
  });

  if (filters.sort === 'price-asc') {
    result = [...result].sort((a, b) => Number(a.price) - Number(b.price));
  } else if (filters.sort === 'price-desc') {
    result = [...result].sort((a, b) => Number(b.price) - Number(a.price));
  } else {
    result = [...result].sort((a, b) => {
      const left = new Date(b._createdAt ?? b.createdAt ?? 0).getTime();
      const right = new Date(a._createdAt ?? a.createdAt ?? 0).getTime();
      return left - right;
    });
  }

  return result;
}

export function getActiveCatalogChips(filters: CatalogFilters): ActiveCatalogChip[] {
  return [
    filters.category && { key: 'category', label: filters.category },
    filters.color && { key: 'color', label: `Color: ${filters.color}` },
    filters.size && { key: 'size', label: `Talla: ${filters.size}` },
    filters.minPrice && { key: 'minPrice', label: `Desde RD$${filters.minPrice}` },
    filters.maxPrice && { key: 'maxPrice', label: `Hasta RD$${filters.maxPrice}` },
  ].filter(Boolean) as ActiveCatalogChip[];
}
