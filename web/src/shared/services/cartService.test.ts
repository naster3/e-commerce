import { beforeEach, describe, expect, it, vi } from 'vitest';
import cartService from './cartService';
import apiClient from '../apiClient';

vi.mock('../apiClient', () => ({
  default: {
    get: vi.fn(),
    post: vi.fn(),
    patch: vi.fn(),
    delete: vi.fn(),
  },
}));

type MockedApiClient = {
  get: ReturnType<typeof vi.fn>;
  post: ReturnType<typeof vi.fn>;
  patch: ReturnType<typeof vi.fn>;
  delete: ReturnType<typeof vi.fn>;
};

const mockedApiClient = apiClient as unknown as MockedApiClient;

describe('cartService contract', () => {
  beforeEach(() => {
    vi.clearAllMocks();
  });

  it('sends backend-compatible payload in addItem', async () => {
    mockedApiClient.post.mockResolvedValue({ data: { id: 'cart-1' } });

    await cartService.addItem('cart-1', {
      productId: 'prod-001',
      name: 'Camiseta premium',
      qty: 2,
      unitPrice: { amount: '12.34', currency: 'DOP' },
      metadata: { color: 'negro' },
    });

    expect(mockedApiClient.post).toHaveBeenCalledWith('/carts/cart-1/items', {
      sku: 'PROD-001',
      name: 'Camiseta premium',
      qty: 2,
      unit_price: '12.34',
      metadata: {
        color: 'negro',
        product_id: 'prod-001',
      },
    });
  });

  it('auto-fixes invalid qty and price in addItem', async () => {
    mockedApiClient.post.mockResolvedValue({ data: { id: 'cart-1' } });

    await cartService.addItem('cart-1', {
      name: 'AB',
      qty: 0,
      unitPrice: -90,
    });

    const [, payload] = mockedApiClient.post.mock.calls[0] as [string, { qty: number; unit_price: string; sku: string }];

    expect(payload.qty).toBe(1);
    expect(payload.unit_price).toBe('0.00');
    expect(payload.sku).toMatch(/^SKU-\d+$/);
  });

  it('clamps qty to valid backend range in updateItem', async () => {
    mockedApiClient.patch.mockResolvedValue({ data: { id: 'cart-1' } });

    await cartService.updateItem('cart-1', 'item-1', 999);
    await cartService.updateItem('cart-1', 'item-1', -2);

    expect(mockedApiClient.patch).toHaveBeenNthCalledWith(1, '/carts/cart-1/items/item-1', {
      qty: 10,
    });
    expect(mockedApiClient.patch).toHaveBeenNthCalledWith(2, '/carts/cart-1/items/item-1', {
      qty: 1,
    });
  });

  it('supports optional createCart payload fields with normalized currency', async () => {
    mockedApiClient.post.mockResolvedValue({ data: { id: 'cart-1' } });

    await cartService.createCart({ userId: 'user-123', currency: 'dop' });

    expect(mockedApiClient.post).toHaveBeenCalledWith('/carts', {
      user_id: 'user-123',
      currency: 'DOP',
    });
  });

  it('calculatePrices uses GET /carts/:cartId/prices (not /calculate)', async () => {
    mockedApiClient.get.mockResolvedValue({ data: { id: 'cart-1' } });

    await cartService.calculatePrices('cart-1');

    expect(mockedApiClient.get).toHaveBeenCalledWith('/carts/cart-1/prices');
    for (const [url] of mockedApiClient.get.mock.calls as Array<[string]>) {
      expect(String(url)).not.toContain('/calculate');
    }
  });

  it('clearCart removes items one by one and never calls DELETE /carts/:cartId', async () => {
    mockedApiClient.get.mockResolvedValue({
      data: {
        id: 'cart-1',
        items: [{ id: 'item-1' }, { id: 'item-2' }],
      },
    });
    mockedApiClient.delete.mockResolvedValue({ data: {} });

    await cartService.clearCart('cart-1');

    expect(mockedApiClient.delete).toHaveBeenNthCalledWith(1, '/carts/cart-1/items/item-1');
    expect(mockedApiClient.delete).toHaveBeenNthCalledWith(2, '/carts/cart-1/items/item-2');

    for (const [url] of mockedApiClient.delete.mock.calls as Array<[string]>) {
      expect(url).not.toBe('/carts/cart-1');
    }
  });
});
