import { useOrderDetailPage } from '../../app/hooks';
import { formatOrderDate, formatOrderMoney } from '../../shared/utils';
import {
  OrderActionBar,
  OrderAddresses,
  OrderDetailTabs,
  OrderItemsTable,
  OrderStatusPill,
  OrderTimeline,
} from '../../components/commerces/order';
import Spinner from '../../components/ui/Spinner';

const OrderDetailPage = () => {
  const {
    activeTab,
    canCancel,
    canPay,
    canShip,
    error,
    handleCancel,
    handlePay,
    handleShip,
    isLoading,
    navigate,
    order,
    setActiveTab,
    timeline,
  } = useOrderDetailPage();

  if (isLoading && !order) {
    return (
      <div className="container-shell py-12">
        <section className="hero-panel flex min-h-[320px] items-center justify-center">
          <div className="text-center">
            <Spinner size="lg" />
            <p className="mt-4 text-sm text-slate-500">Cargando detalle de la orden...</p>
          </div>
        </section>
      </div>
    );
  }

  if (error || !order) {
    return (
      <div className="container-shell py-12">
        <section className="hero-panel mx-auto max-w-3xl p-8 text-center md:p-10">
          <p className="eyebrow">Commerce / Ordenes</p>
          <h2 className="mt-3 font-serif text-4xl text-ink md:text-5xl">
            Orden no encontrada
          </h2>
          <p className="mt-4 text-slate-600">
            La orden que buscas no existe o ya no esta disponible dentro de tu cuenta.
          </p>
          <button
            onClick={() => navigate('/commerce/orders')}
            className="btn btn-secondary mt-6"
            type="button"
          >
            Volver a ordenes
          </button>
        </section>
      </div>
    );
  }

  return (
    <div className="container-shell space-y-8 py-8 md:space-y-10 md:py-10">
      <section className="hero-panel p-6 md:p-8">
        <div className="grid gap-8 lg:grid-cols-[1fr_auto] lg:items-end">
          <div className="space-y-4">
            <button
              onClick={() => navigate('/commerce/orders')}
              className="inline-flex items-center gap-2 text-sm font-semibold uppercase tracking-[0.16em] text-[#5e554c] transition hover:text-black"
              type="button"
            >
              &lt;- Volver a ordenes
            </button>

            <div className="space-y-3">
              <p className="eyebrow">Commerce / Orden</p>
              <div className="flex flex-wrap items-center gap-3">
                <h1 className="font-serif text-4xl text-ink md:text-5xl">{order.id}</h1>
                <div className="mt-1">
                  <OrderStatusPill status={order.status} />
                </div>
              </div>
              <p className="max-w-2xl text-sm text-slate-600 md:text-base">
                Pedido realizado por {order.customer.name} el {formatOrderDate(order.createdAt)}.
                Desde aqui puedes revisar items, direcciones y timeline sin romper la continuidad
                visual de la tienda.
              </p>
            </div>
          </div>

          <div className="rounded-[1.75rem] border border-[#e5ddd2] bg-[#171717] p-6 text-white lg:min-w-[280px]">
            <p className="eyebrow text-white/55">Total de la orden</p>
            <p className="mt-4 text-4xl font-semibold">
              {formatOrderMoney(order.total, order.currency)}
            </p>
            <p className="mt-2 text-sm text-white/68">{order.currency}</p>
            <p className="mt-5 text-sm text-white/68">{order.customer.email}</p>
          </div>
        </div>
      </section>

      <OrderDetailTabs activeTab={activeTab} onChange={setActiveTab} />

      {activeTab === 'details' ? (
        <div className="space-y-6">
          <OrderActionBar
            canPay={canPay}
            canShip={canShip}
            canCancel={canCancel}
            isLoading={isLoading}
            onPay={handlePay}
            onShip={handleShip}
            onCancel={handleCancel}
          />

          <div className="surface p-6">
            <p className="eyebrow">Cliente</p>
            <h3 className="mt-2 text-xl font-semibold text-ink">Datos del comprador.</h3>
            <dl className="mt-5 grid grid-cols-1 gap-4 sm:grid-cols-2">
              <div>
                <dt className="text-sm font-medium text-slate-500">Nombre</dt>
                <dd className="mt-1 text-sm text-ink">{order.customer.name}</dd>
              </div>
              <div>
                <dt className="text-sm font-medium text-slate-500">Email</dt>
                <dd className="mt-1 text-sm text-ink">{order.customer.email}</dd>
              </div>
            </dl>
          </div>

          <OrderItemsTable items={order.items} currency={order.currency} />

          <OrderAddresses
            shippingAddress={order.shippingAddress}
            billingAddress={order.billingAddress}
          />
        </div>
      ) : (
        <div className="surface p-6 md:p-8">
          <p className="eyebrow">Timeline</p>
          <h3 className="mt-2 text-xl font-semibold text-ink">Historial de eventos.</h3>
          {timeline ? (
            <div className="mt-6">
              <OrderTimeline events={timeline.events} />
            </div>
          ) : (
            <div className="flex justify-center py-10">
              <Spinner />
            </div>
          )}
        </div>
      )}
    </div>
  );
};

export default OrderDetailPage;
