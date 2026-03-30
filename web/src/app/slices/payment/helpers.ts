import type { PaymentState } from './types';

export const createPaymentInitialState = (): PaymentState => ({
  currentStep: 1,
  paymentMethod: 'credit',
  billingInfo: {
    firstName: '',
    lastName: '',
    email: '',
    phone: '',
    address: '',
    city: '',
    zipCode: '',
    country: 'DO',
  },
  cardInfo: {
    cardNumber: '',
    expiryDate: '',
    cvv: '',
    cardName: '',
  },
  paypalEmail: '',
  saveInfo: false,
  acceptTerms: false,
  orderTotal: 0,
  processing: false,
  paymentResult: null,
  errors: {},
});

export const parsePaymentError = (error: unknown): unknown => {
  const maybeAxiosError = error as {
    response?: { data?: { error?: unknown } };
  };

  return maybeAxiosError.response?.data?.error || 'Error al procesar el pago';
};
