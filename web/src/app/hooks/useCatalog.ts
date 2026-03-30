import { animate, type JSAnimation } from 'animejs';
import { useCallback, useEffect, useMemo, useRef, useState } from 'react';
import { useSearchParams } from 'react-router-dom';
import { PAGE_SIZE } from '../../components/storefront/catalog/catalog.config';
import {
  getActiveCatalogChips,
  getCatalogFilterOptions,
  getFilteredCatalogProducts,
  getPriceRangeError,
} from '../../components/storefront/catalog/catalog.helpers';
import type {
  CatalogFilters,
  CatalogProduct,
  CatalogStatus,
} from '../../components/storefront/catalog/types';
import productService from '../../shared/services/productService';

export function useCatalog() {
  const [searchParams] = useSearchParams();
  const [status, setStatus] = useState<CatalogStatus>('loading');
  const [products, setProducts] = useState<CatalogProduct[]>([]);
  const [visibleCount, setVisibleCount] = useState(PAGE_SIZE);
  const [showFilters, setShowFilters] = useState(false);
  const [renderFilterPanel, setRenderFilterPanel] = useState(false);
  const filterPanelRef = useRef<HTMLDivElement | null>(null);
  const filterPanelAnimationRef = useRef<JSAnimation | null>(null);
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
      const data = await productService.getProducts({ limit: 200 });
      setProducts(Array.isArray(data) ? (data as CatalogProduct[]) : []);
      setStatus('ready');
    } catch {
      setStatus('error');
    }
  }, []);

  useEffect(() => {
    void loadProducts();
  }, [loadProducts]);

  useEffect(() => {
    setFilters((prev) => ({
      ...prev,
      category: searchParams.get('category') || '',
      sort: searchParams.get('sort') || 'newest',
    }));
  }, [searchParams]);

  const searchTerm = searchParams.get('q') || '';

  useEffect(() => {
    setVisibleCount(PAGE_SIZE);
  }, [filters, searchTerm]);

  useEffect(() => {
    const panelNode = filterPanelRef.current;
    const isMobile = window.matchMedia('(max-width: 767px)').matches;

    if (window.matchMedia('(prefers-reduced-motion: reduce)').matches) {
      setRenderFilterPanel(showFilters);
      if (panelNode) {
        panelNode.style.opacity = showFilters ? '1' : '0';
        panelNode.style.transform = 'translate3d(0, 0, 0) scale(1)';
      }
      return;
    }

    if (showFilters) {
      setRenderFilterPanel(true);
      return;
    }

    if (!panelNode) {
      setRenderFilterPanel(false);
      return;
    }

    filterPanelAnimationRef.current?.cancel();
    filterPanelAnimationRef.current = animate(panelNode, {
      opacity: [1, 0],
      y: [0, isMobile ? -14 : -10],
      scale: [1, isMobile ? 0.97 : 0.985],
      duration: isMobile ? 260 : 240,
      ease: 'outExpo',
      onComplete: () => {
        setRenderFilterPanel(false);
      },
    });

    return () => {
      filterPanelAnimationRef.current?.cancel();
    };
  }, [showFilters]);

  useEffect(() => {
    if (!renderFilterPanel || !showFilters) return;

    const panelNode = filterPanelRef.current;
    const isMobile = window.matchMedia('(max-width: 767px)').matches;
    if (!panelNode || window.matchMedia('(prefers-reduced-motion: reduce)').matches) {
      return;
    }

    filterPanelAnimationRef.current?.cancel();
    panelNode.style.opacity = '0';
    panelNode.style.transform = `translate3d(0, ${isMobile ? '-18px' : '-12px'}, 0) scale(${isMobile ? '0.965' : '0.98'})`;

    filterPanelAnimationRef.current = animate(panelNode, {
      opacity: [0, 1],
      y: [isMobile ? -18 : -12, 0],
      scale: [isMobile ? 0.965 : 0.98, 1],
      duration: isMobile ? 420 : 360,
      ease: 'outExpo',
    });

    return () => {
      filterPanelAnimationRef.current?.cancel();
    };
  }, [renderFilterPanel, showFilters]);

  const { categories, colors, sizes } = useMemo(
    () => getCatalogFilterOptions(products),
    [products]
  );

  const { minPrice, maxPrice, hasPriceRangeError } = useMemo(
    () => getPriceRangeError(filters),
    [filters]
  );

  const filteredProducts = useMemo(
    () =>
      getFilteredCatalogProducts({
        products,
        filters,
        searchTerm,
        minPrice,
        maxPrice,
        hasPriceRangeError,
      }),
    [filters, hasPriceRangeError, maxPrice, minPrice, products, searchTerm]
  );

  const visibleProducts = filteredProducts.slice(0, visibleCount);
  const canLoadMore = visibleCount < filteredProducts.length;
  const activeChips = useMemo(() => getActiveCatalogChips(filters), [filters]);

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

  return {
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
    loadMore: () => setVisibleCount((value) => value + PAGE_SIZE),
  };
}

export default useCatalog;
