export type ProductFilters = Record<string, unknown>;
export type ProductsResponse = { data?: any[] } | any[];

export const extractItems = (response: ProductsResponse | undefined): any[] => {
  if (!response) return [];
  return Array.isArray(response) ? response : response.data || [];
};

export const PRODUCT_KEYS = {
  all: ['products'],
  list: (filters: ProductFilters) => [...PRODUCT_KEYS.all, 'list', filters],
  details: (id: string) => [...PRODUCT_KEYS.all, 'detail', id],
  featured: (limit: number) => [...PRODUCT_KEYS.all, 'featured', limit],
  onSale: (limit: number) => [...PRODUCT_KEYS.all, 'onSale', limit],
  categories: ['categories'],
};
