import { createSlice, type PayloadAction } from '@reduxjs/toolkit';
import { createPaymentInitialState } from './payment/helpers';
import { processPayment } from './payment/thunks';
import type { BillingInfo, CardInfo, PaymentState } from './payment/types';

const initialState: PaymentState = createPaymentInitialState();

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
    resetPayment: () => createPaymentInitialState(),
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

export { processPayment } from './payment/thunks';
export { PAYMENT_METHODS } from './payment/config';
export {
  selectCurrentStep,
  selectPaymentMethod,
  selectBillingInfo,
  selectCardInfo,
  selectPaypalEmail,
  selectSaveInfo,
  selectAcceptTerms,
  selectOrderTotal,
  selectProcessing,
  selectPaymentResult,
  selectPaymentErrors,
  selectSubtotal,
  selectTax,
} from './payment/selectors';

export default paymentSlice.reducer;
