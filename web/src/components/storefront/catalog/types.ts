import type { ProductCardItem } from '../product-card';

export type CatalogProduct = ProductCardItem & {
  _id: string;
  _createdAt?: string;
  createdAt?: string;
};

export type CatalogStatus = 'loading' | 'ready' | 'error';

export type CatalogFilters = {
  category: string;
  color: string;
  size: string;
  minPrice: string;
  maxPrice: string;
  sort: string;
};

export type ActiveCatalogChip = {
  key: keyof CatalogFilters;
  label: string;
};
