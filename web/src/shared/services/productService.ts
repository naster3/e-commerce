
import apiClient from '../apiClient';

type ApiEnvelope<T> = {
  success?: boolean;
  data?: T;
  message?: string;
  metadata?: Record<string, unknown>;
};

const extractPayload = <T>(payload: T | ApiEnvelope<T>): T => {
  if (
    payload &&
    typeof payload === 'object' &&
    'success' in (payload as Record<string, unknown>) &&
    'data' in (payload as Record<string, unknown>)
  ) {
    return (payload as ApiEnvelope<T>).data as T;
  }

  return payload as T;
};

const productService = {
  getProducts: async (filters: Record<string, unknown> = {}) => {
    const validFilters = Object.entries(filters).reduce<Record<string, unknown>>((acc, [key, value]) => {
      if (
        value !== undefined &&
        value !== null &&
        value !== '' &&
        (key !== 'category' || value !== 'Todos')
      ) {
        const snakeCaseKey = key.replace(/([A-Z])/g, (match) => {
          return `_${match.toLowerCase()}`;
        });
        acc[snakeCaseKey] = value;
      }
      return acc;
    }, {});

    const response = await apiClient.get('/api/products/', {
      params: validFilters,
    });
    return extractPayload(response.data);
  },

  getProductById: async (productId: string) => {
    const response = await apiClient.get(`/api/products/${productId}`);
    return extractPayload(response.data);
  },

  getProductBySlug: async (slug: string) => {
    const products = await productService.getProducts({ limit: 500 });
    if (!Array.isArray(products)) {
      return null;
    }

    return (
      products.find((product) => String((product as { slug?: string }).slug || '') === slug) || null
    );
  },

  searchProducts: async (searchTerm: string) => {
    const response = await apiClient.get('/api/products/search', {
      params: { q: searchTerm },
    });
    return extractPayload(response.data);
  },

  getCategories: async () => {
    const response = await apiClient.get('/api/products/categories');
    return extractPayload(response.data);
  },

  getFeaturedProducts: async (limit = 10) => {
    const response = await apiClient.get('/api/products/featured', {
      params: { limit },
    });
    return extractPayload(response.data);
  },

  getProductsOnSale: async (limit = 20) => {
    const response = await apiClient.get('/api/products/on-sale', {
      params: { limit },
    });
    return extractPayload(response.data);
  },

  getRelatedProducts: async (productId: string, limit: number = 5) => {
    const response = await apiClient.get(`/api/products/${productId}/related`, {
      params: { limit },
    });
    return extractPayload(response.data);
  },

  getProductStats: async () => {
    const response = await apiClient.get('/api/products/stats');
    return extractPayload(response.data);
  },

  customQuery: async (query: string, params: Record<string, unknown> = {}) => {
    const response = await apiClient.post('/api/products/query', {
      query,
      params,
    });
    return extractPayload(response.data);
  },
};

export default productService;
