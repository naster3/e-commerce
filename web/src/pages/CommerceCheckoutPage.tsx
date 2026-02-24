import { useMemo, useState } from 'react';
import type { ChangeEvent, FormEvent } from 'react';
import { useNavigate } from 'react-router-dom';
import { useCart, useOrder } from '../app/hooks';

const initialForm = {
  customerName: '',
  customerEmail: '',
  street: '',
  city: '',
  state: '',
  zipCode: '',
  country: 'DO',
  phone: '',
  paymentMethod: 'credit_card',
};

type CheckoutField = keyof typeof initialForm;

type CartApiItem = {
  id?: string;
  sku?: string;
  name?: string;
  qty?: number;
  unit_price?: { amount?: string | number } | string | number;
  unitPrice?: string | number;
  subtotal?: { amount?: string | number } | string | number;
};

type ApiLikeError = {
  message?: string;
  response?: { data?: { message?: string; error?: string } };
};

export default function CommerceCheckoutPage() {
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

  const toNumber = (value: unknown) => {
    const num = Number(value);
    return Number.isFinite(num) ? num : 0;
  };

  const mapItemToOrderItem = (item: CartApiItem) => ({
    sku: String(item.sku || item.id || item.name || '').trim(),
    name: String(item.name || item.sku || 'Item').trim(),
    quantity: Math.max(1, Number(item.qty || 1)),
    unitPrice: toNumber(item.unit_price && typeof item.unit_price === 'object' ? item.unit_price.amount : item.unit_price ?? item.unitPrice ?? 0),
  });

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
      setError(parsed.message || parsed.response?.data?.message || parsed.response?.data?.error || 'No se pudo crear la orden.');
    } finally {
      setSubmitting(false);
    }
  };

  if (safeItems.length === 0) {
    return (
      <div className="mx-auto max-w-4xl px-4 py-10">
        <div className="rounded-xl border border-slate-200 bg-white p-6 text-center">
          <h1 className="text-2xl font-bold text-slate-900">Checkout</h1>
          <p className="mt-2 text-slate-600">Tu carrito esta vacio.</p>
          <button type="button" onClick={() => navigate('/commerce/shop')} className="btn btn-primary mt-5">
            Ir a la tienda
          </button>
        </div>
      </div>
    );
  }

  return (
    <div className="mx-auto max-w-6xl px-4 py-8">
      <div className="mb-6 flex items-center justify-between">
        <h1 className="text-3xl font-bold text-slate-900">Checkout</h1>
        <button type="button" className="btn btn-secondary" onClick={() => navigate('/commerce/cart')}>
          Volver al carrito
        </button>
      </div>

      <div className="grid gap-6 lg:grid-cols-[1.2fr_0.8fr]">
        <form onSubmit={handleSubmit} className="rounded-xl border border-slate-200 bg-white p-6">
          <h2 className="mb-4 text-lg font-semibold text-slate-900">Datos del cliente</h2>
          <div className="grid gap-4 md:grid-cols-2">
            <input
              className="input"
              placeholder="Nombre completo"
              value={form.customerName}
              onChange={(event: ChangeEvent<HTMLInputElement>) => handleChange('customerName', event.target.value)}
              required
            />
            <input
              className="input"
              type="email"
              placeholder="Correo"
              value={form.customerEmail}
              onChange={(event: ChangeEvent<HTMLInputElement>) => handleChange('customerEmail', event.target.value)}
              required
            />
          </div>

          <h2 className="mb-4 mt-6 text-lg font-semibold text-slate-900">Direccion de envio</h2>
          <div className="grid gap-4 md:grid-cols-2">
            <input className="input md:col-span-2" placeholder="Calle" value={form.street} onChange={(event: ChangeEvent<HTMLInputElement>) => handleChange('street', event.target.value)} required />
            <input className="input" placeholder="Ciudad" value={form.city} onChange={(event: ChangeEvent<HTMLInputElement>) => handleChange('city', event.target.value)} required />
            <input className="input" placeholder="Provincia/Estado" value={form.state} onChange={(event: ChangeEvent<HTMLInputElement>) => handleChange('state', event.target.value)} required />
            <input className="input" placeholder="Codigo postal" value={form.zipCode} onChange={(event: ChangeEvent<HTMLInputElement>) => handleChange('zipCode', event.target.value)} required />
            <input className="input" placeholder="Telefono" value={form.phone} onChange={(event: ChangeEvent<HTMLInputElement>) => handleChange('phone', event.target.value)} />
          </div>

          <h2 className="mb-4 mt-6 text-lg font-semibold text-slate-900">Pago</h2>
          <select
            className="input"
            value={form.paymentMethod}
            onChange={(event: ChangeEvent<HTMLSelectElement>) => handleChange('paymentMethod', event.target.value)}
          >
            <option value="credit_card">Tarjeta de credito</option>
            <option value="debit_card">Tarjeta de debito</option>
            <option value="transfer">Transferencia</option>
          </select>

          {error && (
            <div className="mt-4 rounded-lg border border-red-200 bg-red-50 px-4 py-3 text-sm text-red-700">
              {error}
            </div>
          )}

          <button type="submit" disabled={!canSubmit} className="btn btn-primary mt-6 w-full">
            {submitting ? 'Creando orden...' : 'Confirmar orden'}
          </button>
        </form>

        <aside className="h-fit rounded-xl border border-slate-200 bg-white p-6">
          <h2 className="text-lg font-semibold text-slate-900">Resumen</h2>
          <p className="mt-1 text-sm text-slate-500">Carrito: {cartId || 'N/A'}</p>
          <div className="mt-4 space-y-3">
            {safeItems.map((item, index) => (
              <div key={item.id || `${item.sku || 'item'}-${index}`} className="flex items-start justify-between gap-2 text-sm">
                <div>
                  <p className="font-medium text-slate-800">{item.name || 'Item'}</p>
                  <p className="text-slate-500">x{Number(item.qty || 1)}</p>
                </div>
                <p className="font-semibold text-slate-800">
                  {currency} {toNumber(item.subtotal && typeof item.subtotal === 'object' ? item.subtotal.amount : item.subtotal).toFixed(2)}
                </p>
              </div>
            ))}
          </div>
          <div className="mt-5 border-t border-slate-200 pt-4">
            <p className="flex items-center justify-between text-base font-semibold text-slate-900">
              <span>Total</span>
              <span>
                {currency} {grandTotal.toFixed(2)}
              </span>
            </p>
          </div>
        </aside>
      </div>
    </div>
  );
}
