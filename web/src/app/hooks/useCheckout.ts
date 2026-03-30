import { useMemo, useState, type FormEvent } from 'react';
import { useNavigate } from 'react-router-dom';
import type {
  CartApiItem,
  CheckoutErrors,
  CheckoutForm,
  CheckoutLineItem,
  MoneyLike,
} from '../../components/storefront/checkout/types';
import { calculateTotals } from '../../shared/utils';
import { useCart } from './useCart';

const SHIPPING_FEE = 250;
const FREE_SHIPPING_THRESHOLD = 3500;

const initialForm: CheckoutForm = {
  firstName: '',
  lastName: '',
  email: '',
  phone: '',
  address: '',
  city: '',
  province: '',
  postalCode: '',
  paymentMethod: 'card',
  cardName: '',
  cardNumber: '',
  cardExpiry: '',
  cardCvv: '',
  guestCheckout: true,
  acceptTerms: false,
};

const moneyAmount = (value: MoneyLike) => {
  const candidate =
    value && typeof value === 'object' && 'amount' in value ? value.amount : value;
  const num = Number(candidate);
  return Number.isFinite(num) ? num : 0;
};

const validateForm = (form: CheckoutForm) => {
  const nextErrors: CheckoutErrors = {};
  if (!form.firstName.trim()) nextErrors.firstName = 'Ingresa tu nombre.';
  if (!form.lastName.trim()) nextErrors.lastName = 'Ingresa tu apellido.';
  if (!/^\S+@\S+\.\S+$/.test(form.email)) nextErrors.email = 'Ingresa un correo valido.';
  if (!/^\d{10,12}$/.test(form.phone.replace(/\D/g, ''))) {
    nextErrors.phone = 'Formato invalido. Ej: 8091234567';
  }
  if (!form.address.trim()) nextErrors.address = 'La direccion es obligatoria.';
  if (!form.city.trim()) nextErrors.city = 'Ingresa la ciudad.';
  if (!form.province.trim()) nextErrors.province = 'Ingresa la provincia.';

  if (form.paymentMethod === 'card') {
    if (!form.cardName.trim()) nextErrors.cardName = 'Nombre en tarjeta requerido.';
    if (!/^\d{16}$/.test(form.cardNumber.replace(/\s/g, ''))) {
      nextErrors.cardNumber = 'Numero de tarjeta invalido.';
    }
    if (!/^\d{2}\/\d{2}$/.test(form.cardExpiry)) {
      nextErrors.cardExpiry = 'Usa formato MM/AA.';
    }
    if (!/^\d{3,4}$/.test(form.cardCvv)) {
      nextErrors.cardCvv = 'CVV invalido.';
    }
  }

  if (!form.acceptTerms) {
    nextErrors.acceptTerms = 'Debes aceptar terminos y condiciones.';
  }

  return nextErrors;
};

const useCheckout = () => {
  const navigate = useNavigate();
  const { items, clearCart } = useCart();
  const [form, setForm] = useState<CheckoutForm>(initialForm);
  const [errors, setErrors] = useState<CheckoutErrors>({});
  const [status, setStatus] = useState<'idle' | 'loading' | 'error'>('idle');

  const checkoutItems = useMemo<CheckoutLineItem[]>(() => {
    const source = (Array.isArray(items) ? items : []) as CartApiItem[];
    return source.map((item, index) => ({
      key: String(item.id || item.sku || `item-${index}`),
      name: String(item.name || item.sku || 'Producto'),
      qty: Math.max(1, Number(item.qty || 1)),
      price: moneyAmount(item.unit_price),
    }));
  }, [items]);

  const totals = useMemo(() => {
    const base = calculateTotals(checkoutItems);
    const shipping =
      base.subtotal >= FREE_SHIPPING_THRESHOLD || base.subtotal === 0 ? 0 : SHIPPING_FEE;
    return {
      ...base,
      shipping,
      grandTotal: base.total + shipping,
    };
  }, [checkoutItems]);

  const handleChange = <K extends keyof CheckoutForm>(field: K, value: CheckoutForm[K]) => {
    setForm((prev) => ({ ...prev, [field]: value }));
    if (errors[field]) {
      setErrors((prev) => ({ ...prev, [field]: '' }));
    }
  };

  const handleSubmit = async (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault();
    if (!checkoutItems.length) return;

    const nextErrors = validateForm(form);
    setErrors(nextErrors);
    if (Object.keys(nextErrors).length > 0) return;

    try {
      setStatus('loading');
      await new Promise((resolve) => setTimeout(resolve, 900));
      const orderId = `NV-${Date.now().toString().slice(-6)}`;

      await clearCart();
      navigate(`/order-success/${orderId}`, {
        state: {
          orderId,
          customerName: `${form.firstName} ${form.lastName}`,
          email: form.email,
          items: checkoutItems,
          totals,
          paymentMethod: form.paymentMethod,
        },
      });
    } catch {
      setStatus('error');
    } finally {
      setStatus('idle');
    }
  };

  return {
    checkoutItems,
    errors,
    form,
    handleChange,
    handleSubmit,
    status,
    totals,
  };
};

export default useCheckout;
