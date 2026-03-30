import { Link } from 'react-router-dom';
import { useCartPage } from '../../app/hooks';
import CartItems from '../../components/cart/CartItems';
import CartSummary from '../../components/cart/CartSummary';
import SectionHeading from '../../components/SectionHeading';
import { formatCurrency } from '../../shared/utils';

const Cartpage = () => {
  const {
    addItem,
    checkoutPath,
    clearCart,
    displayItems,
    removeItem,
    shopPath,
    totals,
    updateQuantity,
    upsell,
  } = useCartPage();

  if (displayItems.length === 0) {
    return (
      <div className="container-shell py-10">
        <section className="hero-panel p-8 text-center">
          <h1 className="font-serif text-5xl text-ink">Tu carrito esta vacio</h1>
          <p className="mx-auto mt-4 max-w-xl text-slate-600">
            Aun no has guardado piezas para este pedido. Explora el catalogo y vuelve cuando tengas
            tu seleccion lista.
          </p>
          <Link to={shopPath} className="btn btn-primary mt-6">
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
            eyebrow="Carrito"
            title="Revisa tu pedido sin ruido y con total claridad."
            description="La meta aqui es simple: confirmar que todo se vea bien, reducir dudas y llevarte al checkout con confianza."
          />
          <div className="rounded-[1.75rem] border border-[#e5ddd2] bg-[#171717] p-6 text-white">
            <p className="eyebrow text-white/55">Resumen rapido</p>
            <p className="mt-4 text-4xl font-semibold">{formatCurrency(totals.grandTotal)}</p>
            <p className="mt-2 text-sm text-white/70">
              {totals.missingForFreeShipping > 0
                ? `Te faltan ${formatCurrency(totals.missingForFreeShipping)} para envio gratis.`
                : 'Ya calificas para envio gratis.'}
            </p>
          </div>
        </div>
      </section>

      <div className="grid gap-6 lg:grid-cols-[1.2fr_0.8fr]">
        <CartItems
          items={displayItems}
          onAddUpsell={() => void addItem(upsell, { qty: 1 })}
          onDecrease={(item) => void updateQuantity(item.id, Math.max(1, item.qty - 1))}
          onIncrease={(item) => void updateQuantity(item.id, Math.min(10, item.qty + 1))}
          onRemove={(itemId) => void removeItem(itemId)}
          upsell={upsell}
        />
        <CartSummary
          checkoutPath={checkoutPath}
          grandTotal={totals.grandTotal}
          onClear={() => void clearCart()}
          shipping={totals.shipping}
          shopPath={shopPath}
          subtotal={totals.subtotal}
          tax={totals.tax}
        />
      </div>
    </div>
  );
};

export default Cartpage;
