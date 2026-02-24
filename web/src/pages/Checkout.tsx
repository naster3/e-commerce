import { useMemo, useState } from 'react';
import type { ChangeEvent, FormEvent } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { useCart } from '../app/hooks/useCart';
import { calculateTotals, formatCurrency } from '../lib/money';

const SHIPPING_FEE = 250;
const FREE_SHIPPING_THRESHOLD = 3500;

type MoneyLike =
  | { amount?: string | number; currency?: string }
  | string
  | number
  | null
  | undefined;

type CartApiItem = {
  id?: string;
  sku?: string;
  name?: string;
  qty?: number;
  unit_price?: MoneyLike;
};

type CheckoutLineItem = {
  key: string;
  name: string;
  qty: number;
  price: number;
};

const moneyAmount = (value: MoneyLike) => {
  const candidate =
    value && typeof value === 'object' && 'amount' in value ? value.amount : value;
  const num = Number(candidate);
  return Number.isFinite(num) ? num : 0;
};

type CheckoutForm = {
  firstName: string;
  lastName: string;
  email: string;
  phone: string;
  address: string;
  city: string;
  province: string;
  postalCode: string;
  paymentMethod: 'card' | 'transfer' | 'cash';
  cardName: string;
  cardNumber: string;
  cardExpiry: string;
  cardCvv: string;
  guestCheckout: boolean;
  acceptTerms: boolean;
};

type CheckoutErrors = Partial<Record<keyof CheckoutForm, string>>;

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

const Checkout = () => {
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
    const shipping = base.subtotal >= FREE_SHIPPING_THRESHOLD || base.subtotal === 0 ? 0 : SHIPPING_FEE;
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

  const validate = () => {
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

    setErrors(nextErrors);
    return Object.keys(nextErrors).length === 0;
  };

  const handleSubmit = async (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault();
    if (!checkoutItems.length) return;
    if (!validate()) return;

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

  if (!checkoutItems.length) {
    return (
      <div className="container-shell py-10">
        <section className="surface p-8 text-center">
          <h1 className="page-title">No hay productos en checkout</h1>
          <p className="mt-2 text-slate-500">Agrega productos para completar tu compra.</p>
          <Link to="/catalogo" className="btn btn-primary mt-6">
            Ir al catalogo
          </Link>
        </section>
      </div>
    );
  }

  return (
    <div className="container-shell space-y-6 py-8 md:space-y-8">
      <header className="space-y-2">
        <h1 className="page-title">Checkout</h1>
        <p className="text-slate-500">Sin sorpresas: revisa tu total final antes de pagar.</p>
      </header>

      <div className="grid gap-6 lg:grid-cols-[1.2fr_0.8fr]">
        <form onSubmit={handleSubmit} className="surface space-y-6 p-5 md:p-6">
          <label className="inline-flex items-center gap-2 text-sm text-slate-600">
            <input
              type="checkbox"
              checked={form.guestCheckout}
              onChange={(event: ChangeEvent<HTMLInputElement>) =>
                handleChange('guestCheckout', event.target.checked)
              }
            />
            Continuar como invitado
          </label>

          <section className="space-y-4">
            <h2 className="text-xl font-semibold">Datos de envio</h2>
            <div className="grid gap-4 md:grid-cols-2">
              <input
                className="input"
                placeholder="Nombre"
                value={form.firstName}
                onChange={(event: ChangeEvent<HTMLInputElement>) =>
                  handleChange('firstName', event.target.value)
                }
              />
              <input
                className="input"
                placeholder="Apellido"
                value={form.lastName}
                onChange={(event: ChangeEvent<HTMLInputElement>) =>
                  handleChange('lastName', event.target.value)
                }
              />
            </div>
            {errors.firstName && <p className="text-sm text-danger">{errors.firstName}</p>}
            {errors.lastName && <p className="text-sm text-danger">{errors.lastName}</p>}

            <div className="grid gap-4 md:grid-cols-2">
              <input
                className="input"
                type="email"
                placeholder="Correo"
                value={form.email}
                onChange={(event: ChangeEvent<HTMLInputElement>) =>
                  handleChange('email', event.target.value)
                }
              />
              <input
                className="input"
                type="tel"
                placeholder="Telefono"
                value={form.phone}
                onChange={(event: ChangeEvent<HTMLInputElement>) =>
                  handleChange('phone', event.target.value)
                }
              />
            </div>
            {errors.email && <p className="text-sm text-danger">{errors.email}</p>}
            {errors.phone && <p className="text-sm text-danger">{errors.phone}</p>}

            <input
              className="input"
              placeholder="Direccion"
              value={form.address}
              onChange={(event: ChangeEvent<HTMLInputElement>) =>
                handleChange('address', event.target.value)
              }
            />
            {errors.address && <p className="text-sm text-danger">{errors.address}</p>}

            <div className="grid gap-4 md:grid-cols-3">
              <input
                className="input"
                placeholder="Ciudad"
                value={form.city}
                onChange={(event: ChangeEvent<HTMLInputElement>) =>
                  handleChange('city', event.target.value)
                }
              />
              <input
                className="input"
                placeholder="Provincia"
                value={form.province}
                onChange={(event: ChangeEvent<HTMLInputElement>) =>
                  handleChange('province', event.target.value)
                }
              />
              <input
                className="input"
                placeholder="Codigo postal"
                value={form.postalCode}
                onChange={(event: ChangeEvent<HTMLInputElement>) =>
                  handleChange('postalCode', event.target.value)
                }
              />
            </div>
            {errors.city && <p className="text-sm text-danger">{errors.city}</p>}
            {errors.province && <p className="text-sm text-danger">{errors.province}</p>}
          </section>

          <section className="space-y-4">
            <h2 className="text-xl font-semibold">Metodo de pago</h2>
            <div className="grid gap-2 sm:grid-cols-3">
              {[
                { value: 'card', label: 'Tarjeta' },
                { value: 'transfer', label: 'Transferencia' },
                { value: 'cash', label: 'Contraentrega' },
              ].map((option) => (
                <label
                  key={option.value}
                  className={`rounded-xl border p-3 text-sm font-medium ${
                    form.paymentMethod === option.value
                      ? 'border-primary-500 bg-primary-50 text-primary-700'
                      : 'border-line bg-white text-ink'
                  }`}
                >
                  <input
                    type="radio"
                    className="sr-only"
                    checked={form.paymentMethod === option.value}
                    onChange={() => handleChange('paymentMethod', option.value as CheckoutForm['paymentMethod'])}
                  />
                  {option.label}
                </label>
              ))}
            </div>

            {form.paymentMethod === 'card' && (
              <div className="grid gap-4 md:grid-cols-2">
                <input
                  className="input md:col-span-2"
                  placeholder="Nombre en tarjeta"
                  value={form.cardName}
                  onChange={(event: ChangeEvent<HTMLInputElement>) =>
                    handleChange('cardName', event.target.value)
                  }
                />
                <input
                  className="input"
                  placeholder="Numero de tarjeta"
                  value={form.cardNumber}
                  onChange={(event: ChangeEvent<HTMLInputElement>) =>
                    handleChange('cardNumber', event.target.value)
                  }
                />
                <div className="grid grid-cols-2 gap-4">
                  <input
                    className="input"
                    placeholder="MM/AA"
                    value={form.cardExpiry}
                    onChange={(event: ChangeEvent<HTMLInputElement>) =>
                      handleChange('cardExpiry', event.target.value)
                    }
                  />
                  <input
                    className="input"
                    placeholder="CVV"
                    value={form.cardCvv}
                    onChange={(event: ChangeEvent<HTMLInputElement>) =>
                      handleChange('cardCvv', event.target.value)
                    }
                  />
                </div>
              </div>
            )}
          </section>

          <label className="inline-flex items-center gap-2 text-sm text-slate-600">
            <input
              type="checkbox"
              checked={form.acceptTerms}
              onChange={(event: ChangeEvent<HTMLInputElement>) =>
                handleChange('acceptTerms', event.target.checked)
              }
            />
            Acepto terminos y condiciones
          </label>
          {errors.acceptTerms && <p className="text-sm text-danger">{errors.acceptTerms}</p>}

          {status === 'error' && (
            <div className="rounded-xl border border-danger/30 bg-red-50 p-3 text-sm text-danger">
              No se pudo procesar el pago. Verifica tus datos e intenta de nuevo.
            </div>
          )}

          <div className="flex flex-wrap gap-3 pt-2">
            <button type="submit" className="btn btn-primary" disabled={status === 'loading'}>
              {status === 'loading' ? 'Procesando...' : 'Pagar ahora'}
            </button>
            <Link to="/cart" className="btn btn-secondary">
              Volver al carrito
            </Link>
          </div>
        </form>

        <aside className="surface h-fit p-5 md:sticky md:top-28">
          <h2 className="text-xl font-semibold">Resumen final</h2>
          <div className="mt-4 space-y-3 border-b border-line pb-4 text-sm text-slate-600">
            {checkoutItems.map((item) => (
              <div key={item.key} className="flex justify-between gap-4">
                <span>
                  {item.name} x{item.qty}
                </span>
                <span>{formatCurrency(item.price * item.qty)}</span>
              </div>
            ))}
          </div>
          <div className="mt-4 space-y-2 text-sm">
            <div className="flex justify-between text-slate-600">
              <span>Subtotal</span>
              <span>{formatCurrency(totals.subtotal)}</span>
            </div>
            <div className="flex justify-between text-slate-600">
              <span>Impuestos</span>
              <span>{formatCurrency(totals.tax)}</span>
            </div>
            <div className="flex justify-between text-slate-600">
              <span>Envio</span>
              <span>{totals.shipping === 0 ? 'Gratis' : formatCurrency(totals.shipping)}</span>
            </div>
            <div className="flex justify-between pt-2 text-lg font-semibold text-ink">
              <span>Total final</span>
              <span>{formatCurrency(totals.grandTotal)}</span>
            </div>
          </div>
        </aside>
      </div>
    </div>
  );
};

export default Checkout;
