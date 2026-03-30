import { useCommerceCheckout } from '../../app/hooks';
import CheckoutShell from '../../components/checkout-shell';
import CommerceCheckoutForm from '../../components/commerces/commerce-checkout/CommerceCheckoutForm';
import CommerceCheckoutSummary from '../../components/commerces/commerce-checkout/CommerceCheckoutSummary';

const CheckoutPage = () => {
  const {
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
  } = useCommerceCheckout();

  return (
    <CheckoutShell
      description="Mantuvimos la jerarquia editorial de la tienda para que el cierre de compra se sienta consistente, claro y mucho menos administrativo."
      emptyAction={
        <button type="button" onClick={() => navigate('/commerce/shop')} className="btn btn-primary">
          Ir a la tienda
        </button>
      }
      emptyDescription="Agrega productos en la tienda privada antes de crear la orden."
      emptyEyebrow="Commerce / Checkout"
      emptyTitle="Tu carrito esta vacio."
      eyebrow="Commerce / Checkout"
      form={
        <CommerceCheckoutForm
          canSubmit={canSubmit}
          error={error}
          form={form}
          onChange={handleChange}
          onSubmit={handleSubmit}
          submitting={submitting}
        />
      }
      isEmpty={safeItems.length === 0}
      secondaryAction={
        <button type="button" className="btn btn-secondary" onClick={() => navigate('/commerce/cart')}>
          Volver al carrito
        </button>
      }
      summary={
        <CommerceCheckoutSummary
          cartId={cartId}
          currency={currency}
          grandTotal={grandTotal}
          items={safeItems}
        />
      }
      title="Finaliza la orden privada con el mismo tono sereno del storefront."
      totalDescription="Se crean ordenes privadas con resumen visible y validacion clara antes de confirmar."
      totalLabel="Total de la orden"
      totalValue={`${currency} ${grandTotal.toFixed(2)}`}
    />
  );
};

export default CheckoutPage;
