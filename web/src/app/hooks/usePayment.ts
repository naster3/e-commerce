import { useCallback } from 'react';
import { useDispatch, useSelector } from 'react-redux';
import type { AppDispatch } from '../store';
import {
  processPayment,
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
} from '../slices/paymentSlice';
import {
  formatCVV,
  formatCardNumber,
  formatExpiryDate,
  formatPhone,
} from './payment/paymentFormatters';
import {
  validateBillingStep,
  validatePaymentStep,
} from './payment/paymentValidation';

// Hook principal de payment
export const usePayment = () => {
  const dispatch = useDispatch<AppDispatch>();
  const currentStep = useSelector(selectCurrentStep);
  const paymentMethod = useSelector(selectPaymentMethod);
  const billingInfo = useSelector(selectBillingInfo) as Record<string, string>;
  const cardInfo = useSelector(selectCardInfo) as Record<string, string>;
  const paypalEmail = useSelector(selectPaypalEmail);
  const saveInfo = useSelector(selectSaveInfo);
  const acceptTerms = useSelector(selectAcceptTerms);
  const orderTotal = useSelector(selectOrderTotal);
  const processing = useSelector(selectProcessing);
  const paymentResult = useSelector(selectPaymentResult);
  const errors = useSelector(selectPaymentErrors) as Record<string, string>;
  const subtotal = useSelector(selectSubtotal);
  const tax = useSelector(selectTax);

  // Actions
  const goToStep = useCallback((step: number) => dispatch(setStep(step)), [dispatch]);
  const goNext = useCallback(() => dispatch(nextStep()), [dispatch]);
  const goBack = useCallback(() => dispatch(prevStep()), [dispatch]);
  const changePaymentMethod = useCallback((method: string) => dispatch(setPaymentMethod(method)), [dispatch]);
  const updateBilling = useCallback((data: Record<string, string>) => dispatch(updateBillingInfo(data)), [dispatch]);
  const updateCard = useCallback((data: Record<string, string>) => dispatch(updateCardInfo(data)), [dispatch]);
  const setPaypal = useCallback((email: string) => dispatch(setPaypalEmail(email)), [dispatch]);
  const toggleSaveInfo = useCallback((value: boolean) => dispatch(setSaveInfo(value)), [dispatch]);
  const toggleAcceptTerms = useCallback((value: boolean) => dispatch(setAcceptTerms(value)), [dispatch]);
  const setTotal = useCallback((total: number) => dispatch(setOrderTotal(total)), [dispatch]);
  const setFormErrors = useCallback((errs: Record<string, string>) => dispatch(setErrors(errs)), [dispatch]);
  const clearError = useCallback((field: string) => dispatch(clearFieldError(field)), [dispatch]);
  const clearResult = useCallback(() => dispatch(clearPaymentResult()), [dispatch]);
  const reset = useCallback(() => dispatch(resetPayment()), [dispatch]);

  // Process payment
  const submitPayment = useCallback(async () => {
    const paymentData = {
      amount: orderTotal,
      currency: 'USD',
      paymentMethod,
      billingInfo,
      ...(paymentMethod === 'credit' ? { cardInfo } : {}),
      ...(paymentMethod === 'paypal' ? { paypalEmail } : {}),
    };
    return dispatch(processPayment(paymentData));
  }, [dispatch, orderTotal, paymentMethod, billingInfo, cardInfo, paypalEmail]);

  return {
    // State
    currentStep,
    paymentMethod,
    billingInfo,
    cardInfo,
    paypalEmail,
    saveInfo,
    acceptTerms,
    orderTotal,
    processing,
    paymentResult,
    errors,
    subtotal,
    tax,
    // Actions
    goToStep,
    goNext,
    goBack,
    changePaymentMethod,
    updateBilling,
    updateCard,
    setPaypal,
    toggleSaveInfo,
    toggleAcceptTerms,
    setTotal,
    setFormErrors,
    clearError,
    clearResult,
    reset,
    submitPayment,
  };
};

// Validaciones
export const usePaymentValidation = () => {
  const { billingInfo, cardInfo, paypalEmail, paymentMethod, acceptTerms, setFormErrors } = usePayment();

  const validateStep1 = useCallback(() => {
    const newErrors = validateBillingStep({ billingInfo });
    setFormErrors(newErrors);
    return Object.keys(newErrors).length === 0;
  }, [billingInfo, setFormErrors]);

  const validateStep2 = useCallback(() => {
    const newErrors = validatePaymentStep({
      paymentMethod,
      cardInfo,
      paypalEmail,
      acceptTerms,
    });
    setFormErrors(newErrors);
    return Object.keys(newErrors).length === 0;
  }, [paymentMethod, cardInfo, paypalEmail, acceptTerms, setFormErrors]);

  return { validateStep1, validateStep2 };
};

export { formatCardNumber, formatExpiryDate, formatCVV, formatPhone };
