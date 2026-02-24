
import apiClient from '../apiClient';

const paymentService = {
  processPayment: async (paymentData: Record<string, any>) => {
    const amount = Number(paymentData?.amount || 0);
    const email =
      paymentData?.billingInfo?.email ||
      paymentData?.paypalEmail ||
      'guest@example.com';

    const payload = {
      user_id: email,
      order_id: `order-${Date.now()}`,
      amount,
      currency: paymentData?.currency || 'USD',
      gateway: 'STRIPE',
      customer_email: email,
      payment_method_token: `tok-${Date.now()}`,
    };

    const response = await apiClient.post('/payments/create', payload, {
      idempotencyKey: `payment-${Date.now()}`,
    } as any);

    return {
      data: {
        ...response.data,
        transactionId:
          response.data?.id || response.data?.trace_id || `tx-${Date.now()}`,
      },
    };
  },

  requestRefund: async (paymentId: string, reason: string) => {
    const response = await apiClient.post('/payments/refund', {
      payment_id: paymentId,
      reason,
    });
    return response.data;
  },
};

export default paymentService;
