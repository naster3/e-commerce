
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
    const newErrors: Record<string, string> = {};
    if (!billingInfo.firstName.trim()) newErrors.firstName = 'Nombre es requerido';
    if (!billingInfo.lastName.trim()) newErrors.lastName = 'Apellido es requerido';
    if (!billingInfo.email.trim()) newErrors.email = 'Email es requerido';
    else if (!/\S+@\S+\.\S+/.test(billingInfo.email)) newErrors.email = 'Email inválido';
    if (!billingInfo.phone.trim()) newErrors.phone = 'Teléfono es requerido';
    if (!billingInfo.address.trim()) newErrors.address = 'Dirección es requerida';
    if (!billingInfo.city.trim()) newErrors.city = 'Ciudad es requerida';
    if (!billingInfo.zipCode.trim()) newErrors.zipCode = 'Código postal es requerido';
    setFormErrors(newErrors);
    return Object.keys(newErrors).length === 0;
  }, [billingInfo, setFormErrors]);

  const validateStep2 = useCallback(() => {
    const newErrors: Record<string, string> = {};
    if (paymentMethod === 'credit') {
      if (!cardInfo.cardNumber.trim()) newErrors.cardNumber = 'Número de tarjeta requerido';
      else if (cardInfo.cardNumber.replace(/\s/g, '').length < 16) newErrors.cardNumber = 'Número inválido';
      if (!cardInfo.expiryDate.trim()) newErrors.expiryDate = 'Fecha requerida';
      else if (!/^\d{2}\/\d{2}$/.test(cardInfo.expiryDate)) newErrors.expiryDate = 'Formato MM/YY';
      if (!cardInfo.cvv.trim()) newErrors.cvv = 'CVV requerido';
      else if (cardInfo.cvv.length < 3) newErrors.cvv = 'CVV debe tener 3-4 dígitos';
      if (!cardInfo.cardName.trim()) newErrors.cardName = 'Nombre en tarjeta requerido';
    }
    if (paymentMethod === 'paypal') {
      if (!paypalEmail.trim()) newErrors.paypalEmail = 'Email de PayPal requerido';
      else if (!/\S+@\S+\.\S+/.test(paypalEmail)) newErrors.paypalEmail = 'Email inválido';
    }
    if (!acceptTerms) newErrors.acceptTerms = 'Debes aceptar los términos';
    setFormErrors(newErrors);
    return Object.keys(newErrors).length === 0;
  }, [paymentMethod, cardInfo, paypalEmail, acceptTerms, setFormErrors]);

  return { validateStep1, validateStep2 };
};

// Formateo de inputs
export const formatCardNumber = (value: string) => {
  return value.replace(/\s/g, '').replace(/(.{4})/g, '$1 ').trim().slice(0, 19);
};

export const formatExpiryDate = (value: string) => {
  return value.replace(/\D/g, '').replace(/(\d{2})(\d)/, '$1/$2').slice(0, 5);
};

export const formatCVV = (value: string) => {
  return value.replace(/\D/g, '').slice(0, 4);
};

export const formatPhone = (value: string) => {
  return value.replace(/\D/g, '').slice(0, 10);
};
