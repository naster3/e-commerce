import { Link } from 'react-router-dom';
import { useCheckout } from '../../../app/hooks';
import SectionHeading from '../../SectionHeading';
import { formatCurrency } from '../../../shared/utils';
import CheckoutForm from './CheckoutForm';
import CheckoutSummary from './CheckoutSummary';

const Checkout = () => {
  const { checkoutItems, errors, form, handleChange, handleSubmit, status, totals } =
    useCheckout();

  if (!checkoutItems.length) {
    return (
      <div className="container-shell py-10">
        <section className="hero-panel p-8 text-center">
          <h1 className="font-serif text-5xl text-ink">No hay productos en checkout</h1>
          <p className="mt-4 text-slate-600">Agrega productos para completar tu compra.</p>
          <Link to="/catalogo" className="btn btn-primary mt-6">
            Ir al catalogo
          </Link>
        </section>
      </div>
    );
  }

  return (
    <div className="container-shell space-y-8 py-8 pb-28 md:space-y-10 md:py-12 md:pb-12">
      <section className="hero-panel p-6 md:p-8">
        <div className="grid gap-8 lg:grid-cols-[1.1fr_0.9fr]">
          <SectionHeading
            eyebrow="Checkout"
            title="Un cierre claro, confiable y sin sorpresas."
            description="El objetivo del checkout es reducir friccion: pocos pasos, total visible y confianza suficiente para completar la compra."
          />
          <div className="rounded-[1.75rem] border border-[#e5ddd2] bg-[#171717] p-6 text-white">
            <p className="eyebrow text-white/55">Total a pagar</p>
            <p className="mt-4 text-4xl font-semibold">{formatCurrency(totals.grandTotal)}</p>
            <p className="mt-2 text-sm text-white/70">
              Envio {totals.shipping === 0 ? 'gratis' : 'calculado'} y datos revisables antes de
              confirmar.
            </p>
          </div>
        </div>
      </section>

      <div className="grid gap-6 lg:grid-cols-[1.2fr_0.8fr]">
        <CheckoutForm
          errors={errors}
          form={form}
          onChange={handleChange}
          onSubmit={handleSubmit}
          status={status}
        />
        <CheckoutSummary
          checkoutItems={checkoutItems}
          grandTotal={totals.grandTotal}
          shipping={totals.shipping}
          status={status}
          subtotal={totals.subtotal}
          tax={totals.tax}
        />
      </div>
    </div>
  );
};

export default Checkout;

