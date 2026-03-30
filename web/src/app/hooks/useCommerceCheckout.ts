import { useMemo, useState, type FormEvent } from 'react';
import { useNavigate } from 'react-router-dom';
import type {
  ApiLikeError,
  CartApiItem,
  CheckoutField,
} from '../../components/commerces/commerce-checkout/types';
import { initialForm } from '../../components/commerces/commerce-checkout/types';
import { useCart } from './useCart';
import { useOrder } from './useOrder';

const toNumber = (value: unknown) => {
  const num = Number(value);
  return Number.isFinite(num) ? num : 0;
};

const mapItemToOrderItem = (item: CartApiItem) => ({
  sku: String(item.sku || item.id || item.name || '').trim(),
  name: String(item.name || item.sku || 'Item').trim(),
  quantity: Math.max(1, Number(item.qty || 1)),
  unitPrice: toNumber(
    item.unit_price && typeof item.unit_price === 'object'
      ? item.unit_price.amount
      : item.unit_price ?? item.unitPrice ?? 0
  ),
});

const useCommerceCheckout = () => {
  const navigate = useNavigate();
  const { cartId, items, total, clearCart, isLoading: cartLoading } = useCart();
  const { create, isLoading: orderLoading } = useOrder(null);

  const [form, setForm] = useState(initialForm);
  const [error, setError] = useState('');
  const [submitting, setSubmitting] = useState(false);

  const grandTotal = useMemo(() => Number(total?.amount || 0), [total]);
  const currency = useMemo(() => String(total?.currency || 'DOP'), [total]);
  const safeItems = (items || []) as CartApiItem[];
  const canSubmit = !cartLoading && !orderLoading && !submitting && safeItems.length > 0;

  const handleChange = (field: CheckoutField, value: string) => {
    setForm((prev) => ({ ...prev, [field]: value }));
    if (error) setError('');
  };

  const handleSubmit = async (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault();
    if (!canSubmit) return;

    const orderItems = safeItems.map(mapItemToOrderItem).filter((item) => item.sku && item.name);
    if (orderItems.length === 0) {
      setError('No hay items validos para crear la orden.');
      return;
    }

    const addressPayload = {
      street: form.street,
      city: form.city,
      state: form.state,
      zipCode: form.zipCode,
      country: form.country,
      phone: form.phone || undefined,
    };

    const payload = {
      customer: { name: form.customerName, email: form.customerEmail },
      items: orderItems,
      shippingAddress: addressPayload,
      billingAddress: addressPayload,
      paymentMethod: form.paymentMethod,
      metadata: { cartId },
    };

    try {
      setSubmitting(true);
      const order = await create(payload);
      await clearCart();
      navigate(`/commerce/orders/${String((order as { id?: string })?.id || '')}`);
    } catch (unknownError: unknown) {
      const parsed = unknownError as ApiLikeError;
      setError(
        parsed.message ||
          parsed.response?.data?.message ||
          parsed.response?.data?.error ||
          'No se pudo crear la orden.'
      );
    } finally {
      setSubmitting(false);
    }
  };

  return {
    canSubmit,
    cartId,
    currency,
    error,
    form,
    grandTotal,
    handleChange,
    handleSubmit,
    navigate,
    safeItems,
    submitting,
  };
};

export default useCommerceCheckout;
