import { Link } from 'react-router-dom';
import { useCheckout } from '../../app/hooks';
import CheckoutShell from '../../components/checkout-shell';
import CheckoutForm from '../../components/storefront/checkout/CheckoutForm';
import CheckoutSummary from '../../components/storefront/checkout/CheckoutSummary';
import { formatCurrency } from '../../shared/utils';

const Checkout = () => {
  const { checkoutItems, errors, form, handleChange, handleSubmit, status, totals } =
    useCheckout();

  return (
    <CheckoutShell
      description="El objetivo del checkout es reducir friccion: pocos pasos, total visible y confianza suficiente para completar la compra."
      emptyAction={
        <Link to="/catalogo" className="btn btn-primary">
          Ir al catalogo
        </Link>
      }
      emptyDescription="Agrega productos para completar tu compra."
      emptyTitle="No hay productos en checkout"
      eyebrow="Checkout"
      form={
        <CheckoutForm
          errors={errors}
          form={form}
          onChange={handleChange}
          onSubmit={handleSubmit}
          status={status}
        />
      }
      isEmpty={!checkoutItems.length}
      shellClassName="pb-28 md:pb-12"
      summary={
        <CheckoutSummary
          checkoutItems={checkoutItems}
          grandTotal={totals.grandTotal}
          shipping={totals.shipping}
          status={status}
          subtotal={totals.subtotal}
          tax={totals.tax}
        />
      }
      title="Un cierre claro, confiable y sin sorpresas."
      totalDescription={`Envio ${totals.shipping === 0 ? 'gratis' : 'calculado'} y datos revisables antes de confirmar.`}
      totalLabel="Total a pagar"
      totalValue={formatCurrency(totals.grandTotal)}
    />
  );
};

export default Checkout;
