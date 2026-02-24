import { createSlice, createAsyncThunk, type PayloadAction } from '@reduxjs/toolkit';
import type { RootState } from '../store';
import paymentService from '../../shared/services/paymentService';

// Async Thunks
export const processPayment = createAsyncThunk(
  'payment/processPayment',
  async (
    paymentData: Record<string, unknown>,
    { rejectWithValue }: { rejectWithValue: (value: unknown) => unknown }
  ) => {
    try {
      const response = await paymentService.processPayment(paymentData);
      return response.data;
    } catch (error: unknown) {
      const maybeAxiosError = error as {
        response?: { data?: { error?: unknown } };
      };
      return rejectWithValue(
        maybeAxiosError.response?.data?.error || 'Error al procesar el pago'
      );
    }
  }
);

// Payment methods config
export const PAYMENT_METHODS = {
  credit: { id: 'credit', label: 'Tarjeta de Crédito', icon: 'CreditCard' },
  paypal: { id: 'paypal', label: 'PayPal', icon: 'Wallet' },
  transfer: { id: 'transfer', label: 'Transferencia Bancaria', icon: 'Building' },
};

type BillingInfo = {
  firstName: string;
  lastName: string;
  email: string;
  phone: string;
  address: string;
  city: string;
  zipCode: string;
  country: string;
};

type CardInfo = {
  cardNumber: string;
  expiryDate: string;
  cvv: string;
  cardName: string;
};

type PaymentResult = {
  success: boolean;
  transactionId?: string;
  message: string;
};

type PaymentState = {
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

const initialState: PaymentState = {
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
};

const paymentSlice = createSlice({
  name: 'payment',
  initialState,
  reducers: {
    setStep: (state, action: PayloadAction<number>) => {
      state.currentStep = action.payload;
    },
    nextStep: (state) => {
      if (state.currentStep < 3) state.currentStep += 1;
    },
    prevStep: (state) => {
      if (state.currentStep > 1) state.currentStep -= 1;
    },
    setPaymentMethod: (state, action: PayloadAction<string>) => {
      state.paymentMethod = action.payload;
    },
    updateBillingInfo: (state, action: PayloadAction<Partial<BillingInfo>>) => {
      state.billingInfo = { ...state.billingInfo, ...action.payload };
    },
    updateCardInfo: (state, action: PayloadAction<Partial<CardInfo>>) => {
      state.cardInfo = { ...state.cardInfo, ...action.payload };
    },
    setPaypalEmail: (state, action: PayloadAction<string>) => {
      state.paypalEmail = action.payload;
    },
    setSaveInfo: (state, action: PayloadAction<boolean>) => {
      state.saveInfo = action.payload;
    },
    setAcceptTerms: (state, action: PayloadAction<boolean>) => {
      state.acceptTerms = action.payload;
    },
    setOrderTotal: (state, action: PayloadAction<number>) => {
      state.orderTotal = action.payload;
    },
    setErrors: (state, action: PayloadAction<Record<string, string>>) => {
      state.errors = action.payload;
    },
    clearFieldError: (state, action: PayloadAction<string>) => {
      delete state.errors[action.payload];
    },
    clearPaymentResult: (state) => {
      state.paymentResult = null;
    },
    resetPayment: () => initialState,
  },
  extraReducers: (builder) => {
    builder
      .addCase(processPayment.pending, (state) => {
        state.processing = true;
        state.paymentResult = null;
      })
      .addCase(processPayment.fulfilled, (state, action) => {
        state.processing = false;
        state.paymentResult = {
          success: true,
          transactionId: String(action.payload?.transactionId || ''),
          message: 'Pago procesado exitosamente',
        };
        state.currentStep = 3;
      })
      .addCase(processPayment.rejected, (state, action) => {
        state.processing = false;
        state.paymentResult = {
          success: false,
          message: String(action.payload || 'Error al procesar el pago'),
        };
      });
  },
});

export const {
  setStep,
  nextStep,
  prevStep,
  setPaymentMethod,
  updateBillingInfo,
  updateCardInfo,
  setPaypalEmail,
  setSaveInfo,
  setAcceptTerms,
  setOrderTotal,
  setErrors,
  clearFieldError,
  clearPaymentResult,
  resetPayment,
} = paymentSlice.actions;

// Selectors
export const selectCurrentStep = (state: RootState) => state.payment.currentStep;
export const selectPaymentMethod = (state: RootState) => state.payment.paymentMethod;
export const selectBillingInfo = (state: RootState) => state.payment.billingInfo;
export const selectCardInfo = (state: RootState) => state.payment.cardInfo;
export const selectPaypalEmail = (state: RootState) => state.payment.paypalEmail;
export const selectSaveInfo = (state: RootState) => state.payment.saveInfo;
export const selectAcceptTerms = (state: RootState) => state.payment.acceptTerms;
export const selectOrderTotal = (state: RootState) => state.payment.orderTotal;
export const selectProcessing = (state: RootState) => state.payment.processing;
export const selectPaymentResult = (state: RootState) => state.payment.paymentResult;
export const selectPaymentErrors = (state: RootState) => state.payment.errors;
export const selectSubtotal = (state: RootState) => state.payment.orderTotal * 0.84;
export const selectTax = (state: RootState) => state.payment.orderTotal * 0.16;

export default paymentSlice.reducer;
