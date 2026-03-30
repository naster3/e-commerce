import type { RootState } from '../../store';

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
