export type { CartApiItem, MoneyLike } from '../../../shared/types';

export type CheckoutLineItem = {
  key: string;
  name: string;
  qty: number;
  price: number;
};

export type CheckoutForm = {
  firstName: string;
  lastName: string;
  email: string;
  phone: string;
  address: string;
  city: string;
  province: string;
  postalCode: string;
  paymentMethod: 'card' | 'transfer' | 'cash';
  cardName: string;
  cardNumber: string;
  cardExpiry: string;
  cardCvv: string;
  guestCheckout: boolean;
  acceptTerms: boolean;
};

export type CheckoutErrors = Partial<Record<keyof CheckoutForm, string>>;

