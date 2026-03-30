export const initialForm = {
  customerName: '',
  customerEmail: '',
  street: '',
  city: '',
  state: '',
  zipCode: '',
  country: 'DO',
  phone: '',
  paymentMethod: 'credit_card',
};

export type CheckoutField = keyof typeof initialForm;

export type { ApiLikeError, CartApiItem } from '../../../shared/types';

