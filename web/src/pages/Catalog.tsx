
import { useCallback, useEffect, useMemo, useState } from 'react';
import { Link, useOutletContext, useSearchParams } from 'react-router-dom';
import { SlidersHorizontal, X } from 'lucide-react';
import ProductCard from '../components/ProductCard';
import { sanityClient } from '../lib/sanity.client';
import { getProductsQuery } from '../lib/sanity.queries';

type CatalogProduct = {
  _id: string;
  name?: string;
  brand?: string;
  category?: string;
  colors?: string[];
  sizes?: string[];
  price?: number | string;
  image?: string;
  slug?: string;
  _createdAt?: string;
  createdAt?: string;
};

type CatalogOutletContext = {
  searchTerm?: string;
};

type CatalogFilters = {
  category: string;
  color: string;
  size: string;
  minPrice: string;
  maxPrice: string;
  sort: string;
};

const PAGE_SIZE = 8;

const sortOptions = [
  { value: 'newest', label: 'Más nuevos' },
  { value: 'price-asc', label: 'Precio: menor a mayor' },
  { value: 'price-desc', label: 'Precio: mayor a menor' },
];

const Catalog = () => {
  const { searchTerm = '' } = useOutletContext<CatalogOutletContext>();
  const [searchParams] = useSearchParams();
  const [status, setStatus] = useState('loading');
  const [products, setProducts] = useState<CatalogProduct[]>([]);
  const [visibleCount, setVisibleCount] = useState(PAGE_SIZE);
  const [showFilters, setShowFilters] = useState(false);
  const [filters, setFilters] = useState<CatalogFilters>({
    category: searchParams.get('category') || '',
    color: '',
    size: '',
    minPrice: '',
    maxPrice: '',
    sort: searchParams.get('sort') || 'newest',
  });

  const loadProducts = useCallback(async () => {
    try {
      setStatus('loading');
      const data = await sanityClient.fetch(getProductsQuery);
      setProducts(Array.isArray(data) ? (data as CatalogProduct[]) : []);
      setStatus('ready');
    } catch (error) {
      console.error(error);
      setStatus('error');
    }
  }, []);

  useEffect(() => {
    loadProducts();
  }, [loadProducts]);

  useEffect(() => {
    setVisibleCount(PAGE_SIZE);
  }, [filters, searchTerm]);

  const categories = useMemo(
    () =>
      Array.from(new Set(products.map((product) => product.category || ''))).filter(Boolean),
    [products]
  );

  const colors = useMemo(
    () =>
      Array.from(
        new Set(
          products
            .flatMap((product) => product.colors || [])
            .map((value) => String(value))
            .filter(Boolean)
        )
      ),
    [products]
  );

  const sizes = useMemo(
    () =>
      Array.from(
        new Set(
          products
            .flatMap((product) => product.sizes || [])
            .map((value) => String(value))
            .filter(Boolean)
        )
      ),
    [products]
  );

  const minPrice = filters.minPrice ? Number(filters.minPrice) : null;
  const maxPrice = filters.maxPrice ? Number(filters.maxPrice) : null;
  const hasPriceRangeError = minPrice !== null && maxPrice !== null && minPrice > maxPrice;

  const filteredProducts = useMemo(() => {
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
          product.colors.some((color) => String(color).toLowerCase() === filters.color.toLowerCase()));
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
  }, [products, searchTerm, filters, hasPriceRangeError, minPrice, maxPrice]);

  const visibleProducts = filteredProducts.slice(0, visibleCount);
  const canLoadMore = visibleCount < filteredProducts.length;

  const activeChips = [
    filters.category && { key: 'category', label: filters.category },
    filters.color && { key: 'color', label: `Color: ${filters.color}` },
    filters.size && { key: 'size', label: `Talla: ${filters.size}` },
    filters.minPrice && { key: 'minPrice', label: `Desde RD$${filters.minPrice}` },
    filters.maxPrice && { key: 'maxPrice', label: `Hasta RD$${filters.maxPrice}` },
  ].filter(Boolean) as { key: keyof CatalogFilters; label: string }[];

  const updateFilter = (key: keyof CatalogFilters, value: string) => {
    setFilters((prev) => ({ ...prev, [key]: value }));
  };

  const clearFilters = () => {
    setFilters({
      category: '',
      color: '',
      size: '',
      minPrice: '',
      maxPrice: '',
      sort: filters.sort,
    });
  };

  return (
    <div className="container-shell space-y-6 py-8 md:space-y-8">
      <header className="space-y-3">
        <nav className="text-sm text-slate-500">
          <Link to="/" className="hover:text-primary-600">
            Inicio
          </Link>{' '}
          / <span className="text-ink">Catálogo</span>
        </nav>
        <h1 className="page-title">Catálogo</h1>
        <p className="text-muted">Encuentra piezas premium para cada ocasión.</p>
      </header>

      <section className="surface p-4 md:p-6">
        <div className="flex flex-wrap items-center justify-between gap-3">
          <button
            type="button"
            className="btn btn-secondary"
            onClick={() => setShowFilters((value) => !value)}
          >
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
              onChange={(event) => updateFilter('sort', event.target.value)}
              className="input md:min-w-[260px]"
            >
              {sortOptions.map((option) => (
                <option key={option.value} value={option.value}>
                  {option.label}
                </option>
              ))}
            </select>
          </div>
        </div>

        {showFilters && (
          <div className="mt-4 grid gap-3 md:grid-cols-5">
            <select
              value={filters.category}
              onChange={(event) => updateFilter('category', event.target.value)}
              className="input"
            >
              <option value="">Todas las categorías</option>
              {categories.map((value) => (
                <option key={value} value={value}>
                  {value}
                </option>
              ))}
            </select>
            <select value={filters.size} onChange={(event) => updateFilter('size', event.target.value)} className="input">
              <option value="">Todas las tallas</option>
              {sizes.map((value) => (
                <option key={value} value={value}>
                  {value}
                </option>
              ))}
            </select>
            <select value={filters.color} onChange={(event) => updateFilter('color', event.target.value)} className="input">
              <option value="">Todos los colores</option>
              {colors.map((value) => (
                <option key={value} value={value}>
                  {value}
                </option>
              ))}
            </select>
            <input
              value={filters.minPrice}
              onChange={(event) => updateFilter('minPrice', event.target.value)}
              className="input"
              placeholder="Precio mínimo"
              inputMode="numeric"
            />
            <input
              value={filters.maxPrice}
              onChange={(event) => updateFilter('maxPrice', event.target.value)}
              className="input"
              placeholder="Precio máximo"
              inputMode="numeric"
            />
          </div>
        )}

        {hasPriceRangeError && (
          <p className="mt-3 text-sm text-danger">Revisa el rango de precio: mínimo no puede ser mayor que máximo.</p>
        )}

        <div className="mt-4 flex flex-wrap items-center gap-2">
          {activeChips.map((chip) => (
            <button
              key={chip.key}
              type="button"
              onClick={() => updateFilter(chip.key, '')}
              className="inline-flex items-center gap-2 rounded-full border border-line bg-white px-3 py-1 text-sm"
            >
              {chip.label}
              <X className="h-3 w-3" />
            </button>
          ))}
          {activeChips.length > 0 && (
            <button type="button" onClick={clearFilters} className="text-sm font-semibold text-primary-600">
              Limpiar filtros
            </button>
          )}
        </div>
      </section>

      <div className="flex items-center justify-between">
        <p className="text-sm text-slate-500">{filteredProducts.length} resultados</p>
      </div>

      {status === 'loading' && (
        <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-4">
          {Array.from({ length: 8 }).map((_, index) => (
            <div key={index} className="h-[300px] animate-pulse rounded-2xl bg-slate-200" />
          ))}
        </div>
      )}

      {status === 'error' && (
        <div className="surface p-6">
          <p className="text-danger">No se pudo cargar el catálogo. Intenta nuevamente.</p>
          <button type="button" className="btn btn-secondary mt-3" onClick={loadProducts}>
            Reintentar
          </button>
        </div>
      )}

      {status === 'ready' && filteredProducts.length === 0 && (
        <div className="surface p-6 text-slate-600">No hay productos con estos filtros.</div>
      )}

      {status === 'ready' && visibleProducts.length > 0 && (
        <section className="space-y-5">
          <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-4">
            {visibleProducts.map((product) => (
              <ProductCard key={product._id} product={product} />
            ))}
          </div>
          {canLoadMore && (
            <div className="flex justify-center">
              <button
                type="button"
                className="btn btn-secondary"
                onClick={() => setVisibleCount((value) => value + PAGE_SIZE)}
              >
                Cargar más
              </button>
            </div>
          )}
        </section>
      )}
    </div>
  );
};

export default Catalog;
