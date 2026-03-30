import type { ChangeEvent, FormEvent } from 'react';
import { Link } from 'react-router-dom';
import type { CheckoutErrors, CheckoutForm as CheckoutFormValues } from './types';

type CheckoutFormProps = {
  errors: CheckoutErrors;
  form: CheckoutFormValues;
  onChange: <K extends keyof CheckoutFormValues>(field: K, value: CheckoutFormValues[K]) => void;
  onSubmit: (event: FormEvent<HTMLFormElement>) => void;
  status: 'idle' | 'loading' | 'error';
};

const PAYMENT_OPTIONS = [
  { value: 'card', label: 'Tarjeta' },
  { value: 'transfer', label: 'Transferencia' },
  { value: 'cash', label: 'Contraentrega' },
] as const;

const CheckoutForm = ({ errors, form, onChange, onSubmit, status }: CheckoutFormProps) => {
  return (
    <form
      id="checkout-form"
      onSubmit={onSubmit}
      className="rounded-[2rem] border border-[#e5ddd2] bg-white p-5 shadow-sm md:p-6"
    >
      <div className="space-y-8">
        <label className="inline-flex items-center gap-2 text-sm text-slate-600">
          <input
            type="checkbox"
            checked={form.guestCheckout}
            onChange={(event: ChangeEvent<HTMLInputElement>) =>
              onChange('guestCheckout', event.target.checked)
            }
          />
          Continuar como invitado
        </label>

        <section className="space-y-4">
          <h2 className="font-serif text-3xl leading-none text-ink">Datos de envio</h2>
          <div className="grid gap-4 md:grid-cols-2">
            <input
              className="input"
              placeholder="Nombre"
              value={form.firstName}
              onChange={(event: ChangeEvent<HTMLInputElement>) =>
                onChange('firstName', event.target.value)
              }
            />
            <input
              className="input"
              placeholder="Apellido"
              value={form.lastName}
              onChange={(event: ChangeEvent<HTMLInputElement>) =>
                onChange('lastName', event.target.value)
              }
            />
          </div>
          {errors.firstName ? <p className="text-sm text-danger">{errors.firstName}</p> : null}
          {errors.lastName ? <p className="text-sm text-danger">{errors.lastName}</p> : null}

          <div className="grid gap-4 md:grid-cols-2">
            <input
              className="input"
              type="email"
              placeholder="Correo"
              value={form.email}
              onChange={(event: ChangeEvent<HTMLInputElement>) =>
                onChange('email', event.target.value)
              }
            />
            <input
              className="input"
              type="tel"
              placeholder="Telefono"
              value={form.phone}
              onChange={(event: ChangeEvent<HTMLInputElement>) =>
                onChange('phone', event.target.value)
              }
            />
          </div>
          {errors.email ? <p className="text-sm text-danger">{errors.email}</p> : null}
          {errors.phone ? <p className="text-sm text-danger">{errors.phone}</p> : null}

          <input
            className="input"
            placeholder="Direccion"
            value={form.address}
            onChange={(event: ChangeEvent<HTMLInputElement>) =>
              onChange('address', event.target.value)
            }
          />
          {errors.address ? <p className="text-sm text-danger">{errors.address}</p> : null}

          <div className="grid gap-4 md:grid-cols-3">
            <input
              className="input"
              placeholder="Ciudad"
              value={form.city}
              onChange={(event: ChangeEvent<HTMLInputElement>) =>
                onChange('city', event.target.value)
              }
            />
            <input
              className="input"
              placeholder="Provincia"
              value={form.province}
              onChange={(event: ChangeEvent<HTMLInputElement>) =>
                onChange('province', event.target.value)
              }
            />
            <input
              className="input"
              placeholder="Codigo postal"
              value={form.postalCode}
              onChange={(event: ChangeEvent<HTMLInputElement>) =>
                onChange('postalCode', event.target.value)
              }
            />
          </div>
          {errors.city ? <p className="text-sm text-danger">{errors.city}</p> : null}
          {errors.province ? <p className="text-sm text-danger">{errors.province}</p> : null}
        </section>

        <section className="space-y-4">
          <h2 className="font-serif text-3xl leading-none text-ink">Metodo de pago</h2>
          <div className="grid gap-2 sm:grid-cols-3">
            {PAYMENT_OPTIONS.map((option) => (
              <label
                key={option.value}
                className={`rounded-[1.25rem] border p-4 text-sm font-medium ${
                  form.paymentMethod === option.value
                    ? 'border-[#171717] bg-[#171717] text-white'
                    : 'border-[#e5ddd2] bg-[#fbf6ef] text-ink'
                }`}
              >
                <input
                  type="radio"
                  className="sr-only"
                  checked={form.paymentMethod === option.value}
                  onChange={() => onChange('paymentMethod', option.value)}
                />
                {option.label}
              </label>
            ))}
          </div>

          {form.paymentMethod === 'card' ? (
            <div className="grid gap-4 md:grid-cols-2">
              <input
                className="input md:col-span-2"
                placeholder="Nombre en tarjeta"
                value={form.cardName}
                onChange={(event: ChangeEvent<HTMLInputElement>) =>
                  onChange('cardName', event.target.value)
                }
              />
              <input
                className="input"
                placeholder="Numero de tarjeta"
                value={form.cardNumber}
                onChange={(event: ChangeEvent<HTMLInputElement>) =>
                  onChange('cardNumber', event.target.value)
                }
              />
              <div className="grid grid-cols-2 gap-4">
                <input
                  className="input"
                  placeholder="MM/AA"
                  value={form.cardExpiry}
                  onChange={(event: ChangeEvent<HTMLInputElement>) =>
                    onChange('cardExpiry', event.target.value)
                  }
                />
                <input
                  className="input"
                  placeholder="CVV"
                  value={form.cardCvv}
                  onChange={(event: ChangeEvent<HTMLInputElement>) =>
                    onChange('cardCvv', event.target.value)
                  }
                />
              </div>
            </div>
          ) : null}
        </section>

        <label className="inline-flex items-center gap-2 text-sm text-slate-600">
          <input
            type="checkbox"
            checked={form.acceptTerms}
            onChange={(event: ChangeEvent<HTMLInputElement>) =>
              onChange('acceptTerms', event.target.checked)
            }
          />
          Acepto terminos y condiciones
        </label>
        {errors.acceptTerms ? <p className="text-sm text-danger">{errors.acceptTerms}</p> : null}

        {status === 'error' ? (
          <div className="rounded-[1.25rem] border border-danger/30 bg-red-50 p-3 text-sm text-danger">
            No se pudo procesar el pago. Verifica tus datos e intenta de nuevo.
          </div>
        ) : null}

        <div className="flex flex-wrap gap-3 pt-2">
          <button type="submit" className="btn btn-primary" disabled={status === 'loading'}>
            {status === 'loading' ? 'Procesando...' : 'Pagar ahora'}
          </button>
          <Link to="/cart" className="btn btn-secondary">
            Volver al carrito
          </Link>
        </div>
      </div>
    </form>
  );
};

export default CheckoutForm;
