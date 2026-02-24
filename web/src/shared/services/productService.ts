
import apiClient from '../apiClient';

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
    return response.data;
  },

  getProductById: async (productId: string) => {
    const response = await apiClient.get(`/api/products/${productId}`);
    return response.data;
  },

  searchProducts: async (searchTerm: string) => {
    const response = await apiClient.get('/api/products/search', {
      params: { q: searchTerm },
    });
    return response.data;
  },

  getCategories: async () => {
    const response = await apiClient.get('/api/products/categories');
    return response.data;
  },

  getFeaturedProducts: async (limit = 10) => {
    const response = await apiClient.get('/api/products/featured', {
      params: { limit },
    });
    return response.data;
  },

  getProductsOnSale: async (limit = 20) => {
    const response = await apiClient.get('/api/products/on-sale', {
      params: { limit },
    });
    return response.data;
  },

  getRelatedProducts: async (productId: string, limit: number = 5) => {
    const response = await apiClient.get(`/api/products/${productId}/related`, {
      params: { limit },
    });
    return response.data;
  },

  getProductStats: async () => {
    const response = await apiClient.get('/api/products/stats');
    return response.data;
  },

  customQuery: async (query: string, params: Record<string, unknown> = {}) => {
    const response = await apiClient.post('/api/products/query', {
      query,
      params,
    });
    return response.data;
  },
};

export default productService;
