
/**
 * hooks/useProducts.js
 * Gestion de productos usando TanStack Query
 */
import { useQuery } from '@tanstack/react-query';
import { useState, useCallback } from 'react';
import { productService } from '../../shared/services';
import {
  extractItems,
  PRODUCT_KEYS,
  type ProductFilters,
  type ProductsResponse,
} from './products/productQueries';

export const useProducts = (initialFilters: ProductFilters = {}) => {
  const [filters, setFilters] = useState(initialFilters);

  const query = useQuery({
    queryKey: PRODUCT_KEYS.list(filters),
    queryFn: () => productService.getProducts(filters),
    placeholderData: (previousData) => previousData,
    staleTime: 1000 * 60 * 5,
  });

  const updateFilters = useCallback((newFilters: ProductFilters) => {
    setFilters((prev) => ({ ...prev, ...newFilters }));
  }, []);

  const resetFilters = useCallback(() => {
    setFilters({});
  }, []);

  return {
    ...query,
    products: extractItems(query.data as ProductsResponse | undefined),
    filters,
    updateFilters,
    resetFilters,
  };
};

export const useCategories = () => {
  const query = useQuery({
    queryKey: PRODUCT_KEYS.categories,
    queryFn: productService.getCategories,
    staleTime: 1000 * 60 * 60,
    select: (data: unknown) => {
      const asRecord = data as { data?: unknown };
      const categories = Array.isArray(data) ? data : asRecord?.data;
      return ['Todos', ...(Array.isArray(categories) ? categories : [])];
    },
  });

  return {
    ...query,
    categories: query.data || ['Todos'],
  };
};

export const useFeaturedProducts = (limit: number = 10) => {
  const query = useQuery({
    queryKey: PRODUCT_KEYS.featured(limit),
    queryFn: () => productService.getFeaturedProducts(limit),
  });

  return { ...query, products: extractItems(query.data as ProductsResponse | undefined) };
};

export const useProductsOnSale = (limit: number = 20) => {
  const query = useQuery({
    queryKey: PRODUCT_KEYS.onSale(limit),
    queryFn: () => productService.getProductsOnSale(limit),
  });

  return { ...query, products: extractItems(query.data as ProductsResponse | undefined) };
};

export const useProduct = (productId: string | null) =>
  useQuery({
    queryKey: PRODUCT_KEYS.details(productId || ''),
    queryFn: () => productService.getProductById(productId || ''),
    enabled: !!productId,
  });
