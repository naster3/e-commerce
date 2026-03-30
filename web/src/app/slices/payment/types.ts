export type BillingInfo = {
  firstName: string;
  lastName: string;
  email: string;
  phone: string;
  address: string;
  city: string;
  zipCode: string;
  country: string;
};

export type CardInfo = {
  cardNumber: string;
  expiryDate: string;
  cvv: string;
  cardName: string;
};

export type PaymentResult = {
  success: boolean;
  transactionId?: string;
  message: string;
};

export type PaymentState = {
  currentStep: number;
  paymentMethod: string;
  billingInfo: BillingInfo;
  cardInfo: CardInfo;
  paypalEmail: string;
  saveInfo: boolean;
  acceptTerms: boolean;
  orderTotal: number;
  processing: boolean;
  paymentResult: PaymentResult | null;
  errors: Record<string, string>;
};
