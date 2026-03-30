type PaymentValidationInput = {
  billingInfo: Record<string, string>;
  cardInfo: Record<string, string>;
  paypalEmail: string;
  paymentMethod: string;
  acceptTerms: boolean;
};

export const validateBillingStep = ({
  billingInfo,
}: Pick<PaymentValidationInput, 'billingInfo'>): Record<string, string> => {
  const newErrors: Record<string, string> = {};

  if (!billingInfo.firstName?.trim()) newErrors.firstName = 'Nombre es requerido';
  if (!billingInfo.lastName?.trim()) newErrors.lastName = 'Apellido es requerido';
  if (!billingInfo.email?.trim()) newErrors.email = 'Email es requerido';
  else if (!/\S+@\S+\.\S+/.test(billingInfo.email)) newErrors.email = 'Email invalido';
  if (!billingInfo.phone?.trim()) newErrors.phone = 'Telefono es requerido';
  if (!billingInfo.address?.trim()) newErrors.address = 'Direccion es requerida';
  if (!billingInfo.city?.trim()) newErrors.city = 'Ciudad es requerida';
  if (!billingInfo.zipCode?.trim()) newErrors.zipCode = 'Codigo postal es requerido';

  return newErrors;
};

export const validatePaymentStep = ({
  cardInfo,
  paypalEmail,
  paymentMethod,
  acceptTerms,
}: Pick<PaymentValidationInput, 'cardInfo' | 'paypalEmail' | 'paymentMethod' | 'acceptTerms'>): Record<string, string> => {
  const newErrors: Record<string, string> = {};

  if (paymentMethod === 'credit') {
    if (!cardInfo.cardNumber?.trim()) newErrors.cardNumber = 'Numero de tarjeta requerido';
    else if (cardInfo.cardNumber.replace(/\s/g, '').length < 16) newErrors.cardNumber = 'Numero invalido';
    if (!cardInfo.expiryDate?.trim()) newErrors.expiryDate = 'Fecha requerida';
    else if (!/^\d{2}\/\d{2}$/.test(cardInfo.expiryDate)) newErrors.expiryDate = 'Formato MM/YY';
    if (!cardInfo.cvv?.trim()) newErrors.cvv = 'CVV requerido';
    else if (cardInfo.cvv.length < 3) newErrors.cvv = 'CVV debe tener 3-4 digitos';
    if (!cardInfo.cardName?.trim()) newErrors.cardName = 'Nombre en tarjeta requerido';
  }

  if (paymentMethod === 'paypal') {
    if (!paypalEmail.trim()) newErrors.paypalEmail = 'Email de PayPal requerido';
    else if (!/\S+@\S+\.\S+/.test(paypalEmail)) newErrors.paypalEmail = 'Email invalido';
  }

  if (!acceptTerms) newErrors.acceptTerms = 'Debes aceptar los terminos';

  return newErrors;
};
