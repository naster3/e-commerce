import type { ChangeEvent, FormEvent } from 'react';
import type { CheckoutField } from './types';
import { initialForm } from './types';

type CommerceCheckoutFormProps = {
  canSubmit: boolean;
  error: string;
  form: typeof initialForm;
  onChange: (field: CheckoutField, value: string) => void;
  onSubmit: (event: FormEvent<HTMLFormElement>) => void;
  submitting: boolean;
};

const CommerceCheckoutForm = ({
  canSubmit,
  error,
  form,
  onChange,
  onSubmit,
  submitting,
}: CommerceCheckoutFormProps) => {
  return (
    <form onSubmit={onSubmit} className="surface space-y-6 p-6 md:p-7">
      <div className="space-y-1">
        <p className="eyebrow">Datos del cliente</p>
        <h2 className="text-2xl font-semibold text-ink">Confirma quien recibira la orden.</h2>
      </div>
      <div className="grid gap-4 md:grid-cols-2">
        <label className="space-y-2">
          <span className="text-sm font-medium text-ink">Nombre completo</span>
          <input
            className="input"
            id="customerName"
            name="customerName"
            autoComplete="name"
            placeholder="Nombre completo"
            value={form.customerName}
            onChange={(event: ChangeEvent<HTMLInputElement>) =>
              onChange('customerName', event.target.value)
            }
            required
          />
        </label>
        <label className="space-y-2">
          <span className="text-sm font-medium text-ink">Correo</span>
          <input
            className="input"
            id="customerEmail"
            name="customerEmail"
            type="email"
            autoComplete="email"
            placeholder="Correo"
            value={form.customerEmail}
            onChange={(event: ChangeEvent<HTMLInputElement>) =>
              onChange('customerEmail', event.target.value)
            }
            required
          />
        </label>
      </div>

      <div className="space-y-1">
        <p className="eyebrow">Direccion de envio</p>
        <h2 className="text-2xl font-semibold text-ink">Dinos a donde va el pedido.</h2>
      </div>
      <div className="grid gap-4 md:grid-cols-2">
        <label className="space-y-2 md:col-span-2">
          <span className="text-sm font-medium text-ink">Calle</span>
          <input
            className="input"
            id="street"
            name="street"
            autoComplete="street-address"
            placeholder="Calle"
            value={form.street}
            onChange={(event: ChangeEvent<HTMLInputElement>) => onChange('street', event.target.value)}
            required
          />
        </label>
        <label className="space-y-2">
          <span className="text-sm font-medium text-ink">Ciudad</span>
          <input
            className="input"
            id="city"
            name="city"
            autoComplete="address-level2"
            placeholder="Ciudad"
            value={form.city}
            onChange={(event: ChangeEvent<HTMLInputElement>) => onChange('city', event.target.value)}
            required
          />
        </label>
        <label className="space-y-2">
          <span className="text-sm font-medium text-ink">Provincia o estado</span>
          <input
            className="input"
            id="state"
            name="state"
            autoComplete="address-level1"
            placeholder="Provincia o estado"
            value={form.state}
            onChange={(event: ChangeEvent<HTMLInputElement>) => onChange('state', event.target.value)}
            required
          />
        </label>
        <label className="space-y-2">
          <span className="text-sm font-medium text-ink">Codigo postal</span>
          <input
            className="input"
            id="zipCode"
            name="zipCode"
            autoComplete="postal-code"
            placeholder="Codigo postal"
            value={form.zipCode}
            onChange={(event: ChangeEvent<HTMLInputElement>) =>
              onChange('zipCode', event.target.value)
            }
            required
          />
        </label>
        <label className="space-y-2">
          <span className="text-sm font-medium text-ink">Telefono</span>
          <input
            className="input"
            id="phone"
            name="phone"
            autoComplete="tel"
            placeholder="Telefono"
            value={form.phone}
            onChange={(event: ChangeEvent<HTMLInputElement>) => onChange('phone', event.target.value)}
          />
        </label>
      </div>

      <div className="space-y-2">
        <p className="eyebrow">Pago</p>
        <label className="space-y-2">
          <span className="text-sm font-medium text-ink">Metodo de pago</span>
          <select
            className="input"
            id="paymentMethod"
            name="paymentMethod"
            value={form.paymentMethod}
            onChange={(event: ChangeEvent<HTMLSelectElement>) =>
              onChange('paymentMethod', event.target.value)
            }
          >
            <option value="credit_card">Tarjeta de credito</option>
            <option value="debit_card">Tarjeta de debito</option>
            <option value="transfer">Transferencia</option>
          </select>
        </label>
      </div>

      {error ? (
        <div className="mt-4 rounded-lg border border-red-200 bg-red-50 px-4 py-3 text-sm text-red-700">
          {error}
        </div>
      ) : null}

      <button type="submit" disabled={!canSubmit} className="btn btn-primary mt-6 w-full">
        {submitting ? 'Creando orden...' : 'Confirmar orden'}
      </button>
    </form>
  );
};

export default CommerceCheckoutForm;
