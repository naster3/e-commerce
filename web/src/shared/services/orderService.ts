
import apiClient from '../apiClient';

function generateIdempotencyKey() {
  return 'xxxxxxxx-xxxx-4xxx-yxxx-xxxxxxxxxxxx'.replace(/[xy]/g, (c) => {
    const r = (Math.random() * 16) | 0;
    const v = c === 'x' ? r : (r & 0x3) | 0x8;
    return v.toString(16);
  });
}

const orderService = {
  createOrder: async (orderData: Record<string, unknown>) => {
    const idempotencyKey = generateIdempotencyKey();
    const response = await apiClient.post('/orders', orderData, {
      idempotencyKey,
    } as any);
    return response.data;
  },

  listOrders: async ({
    status,
    customerEmail,
    page = 1,
    pageSize = 20,
  }: {
    status?: string;
    customerEmail?: string;
    page?: number;
    pageSize?: number;
  } = {}) => {
    const params: Record<string, string | number> = {
      page,
      page_size: pageSize,
    };

    if (status && status.trim()) {
      params.status = status.trim();
    }

    if (customerEmail && customerEmail.trim()) {
      params.customer_email = customerEmail.trim();
    }

    const response = await apiClient.get('/orders', {
      params,
    });
    return response.data;
  },

  getStatuses: async () => {
    const response = await apiClient.get('/orders/statuses');
    return response.data;
  },

  getOrder: async (orderId: string) => {
    const response = await apiClient.get(`/orders/${orderId}`);
    return response.data;
  },

  payOrder: async (orderId: string) => {
    const idempotencyKey = generateIdempotencyKey();
    const response = await apiClient.post(
      `/orders/${orderId}/pay`,
      {},
      {
        idempotencyKey,
      } as any
    );
    return response.data;
  },

  shipOrder: async (orderId: string, carrier: string) => {
    const response = await apiClient.post(`/orders/${orderId}/ship`, { carrier });
    return response.data;
  },

  cancelOrder: async (orderId: string, reason: string) => {
    const response = await apiClient.post(`/orders/${orderId}/cancel`, { reason });
    return response.data;
  },

  getOrderTimeline: async (orderId: string) => {
    const response = await apiClient.get(`/orders/${orderId}/timeline`);
    return response.data;
  },

  healthCheck: async () => {
    const response = await apiClient.get('/health');
    return response.data;
  },
};

export default orderService;
