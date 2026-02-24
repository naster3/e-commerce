import { beforeEach, describe, expect, it, vi } from 'vitest';
import axios from 'axios';
import apiClient from '../apiClient';
import authService from './authService';
import productService from './productService';
import cartService from './cartService';
import orderService from './orderService';

vi.mock('axios', () => ({
  default: {
    post: vi.fn(),
  },
}));

vi.mock('../apiClient', () => ({
  default: {
    get: vi.fn(),
    post: vi.fn(),
    patch: vi.fn(),
    delete: vi.fn(),
  },
}));

type MockedAxios = {
  post: ReturnType<typeof vi.fn>;
};

type MockedApiClient = {
  get: ReturnType<typeof vi.fn>;
  post: ReturnType<typeof vi.fn>;
  patch: ReturnType<typeof vi.fn>;
  delete: ReturnType<typeof vi.fn>;
};

const mockedAxios = axios as unknown as MockedAxios;
const mockedApiClient = apiClient as unknown as MockedApiClient;

describe('commerce frontend flow contracts', () => {
  beforeEach(() => {
    vi.clearAllMocks();
  });

  it('covers login -> shop -> cart -> checkout -> order detail service flow', async () => {
    mockedAxios.post.mockResolvedValueOnce({
      data: {
        access_token: 'access-token',
        refresh_token: 'refresh-token',
        user: { id: 'user-1', email: 'user@example.com' },
      },
    });

    mockedApiClient.get.mockResolvedValueOnce({
      data: [{ id: 'prod-1', sku: 'SKU-1', name: 'Producto 1', price: 10 }],
    });

    mockedApiClient.post.mockResolvedValueOnce({
      data: { id: '11111111-1111-1111-1111-111111111111', items: [] },
    });
    mockedApiClient.post.mockResolvedValueOnce({
      data: {
        id: '11111111-1111-1111-1111-111111111111',
        items: [{ id: 'item-1', sku: 'SKU-1', qty: 1 }],
      },
    });
    mockedApiClient.get.mockResolvedValueOnce({
      data: {
        id: '11111111-1111-1111-1111-111111111111',
        subtotal: { amount: '10.00', currency: 'USD' },
      },
    });
    mockedApiClient.post.mockResolvedValueOnce({
      data: {
        id: '11111111-1111-1111-1111-111111111111',
        status: 'checked_out',
      },
    });

    mockedApiClient.get.mockResolvedValueOnce({
      data: {
        orders: [{ id: 'ord-1', status: 'CREATED' }],
        total: 1,
        page: 1,
        pageSize: 20,
        totalPages: 1,
      },
    });
    mockedApiClient.get.mockResolvedValueOnce({
      data: { id: 'ord-1', status: 'CREATED', items: [] },
    });

    await authService.login({
      email: 'user@example.com',
      password: 'super-secret-password',
    });
    const products = await productService.getProducts();
    const cart = await cartService.createCart();
    await cartService.addItem(String(cart.id), {
      sku: String(products[0].sku),
      name: String(products[0].name),
      qty: 1,
      unitPrice: Number(products[0].price),
    });
    await cartService.calculatePrices(String(cart.id));
    await cartService.checkout(String(cart.id));
    const listedOrders = await orderService.listOrders();
    const orderDetail = await orderService.getOrder('ord-1');

    expect(mockedAxios.post).toHaveBeenCalledTimes(1);
    expect(mockedApiClient.get).toHaveBeenCalledWith('/api/products/', { params: {} });
    expect(mockedApiClient.post).toHaveBeenCalledWith('/carts', {});
    expect(mockedApiClient.post).toHaveBeenCalledWith(
      `/carts/${cart.id}/items`,
      expect.objectContaining({ sku: 'SKU-1', qty: 1 })
    );
    expect(mockedApiClient.get).toHaveBeenCalledWith(`/carts/${cart.id}/prices`);
    expect(mockedApiClient.post).toHaveBeenCalledWith(`/carts/${cart.id}/checkout`);
    expect(mockedApiClient.get).toHaveBeenCalledWith('/orders', {
      params: {
        status: undefined,
        customer_email: undefined,
        page: 1,
        page_size: 20,
      },
    });
    expect(mockedApiClient.get).toHaveBeenCalledWith('/orders/ord-1');

    expect(Array.isArray(products)).toBe(true);
    expect(Array.isArray(listedOrders.orders)).toBe(true);
    expect(orderDetail.id).toBe('ord-1');
  });
});
