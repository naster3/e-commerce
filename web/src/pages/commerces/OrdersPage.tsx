import type { ComponentProps } from 'react';
import { useOrdersPage } from '../../app/hooks';
import SectionHeading from '../../components/SectionHeading';
import {
  OrderCard,
  OrderFilters,
  OrdersEmptyState,
  OrdersErrorState,
} from '../../components/commerces/order';
import Pagination from '../../components/ui/Pagination';
import Spinner from '../../components/ui/Spinner';

type OrderModel = ComponentProps<typeof OrderCard>['order'];

const OrdersPage = () => {
  const {
    error,
    filters,
    handleCreateOrder,
    handleFiltersChange,
    isLoading,
    navigate,
    orderStatuses,
    orders,
    pagination,
    refresh,
    resetFilters,
    updatePage,
  } = useOrdersPage();
  const totalOrders = pagination.total || orders.length;

  return (
    <div className="container-shell space-y-8 py-8 md:space-y-10 md:py-10">
      <section className="hero-panel p-6 md:p-8">
        <div className="grid gap-8 lg:grid-cols-[1fr_0.78fr] lg:items-end">
          <div className="space-y-5">
            <SectionHeading
              eyebrow="Commerce / Ordenes"
              title="Pedidos y estados en la misma narrativa calma de la tienda."
              description="Filtra, revisa y reacciona sobre ordenes sin caer en una interfaz gris de panel. Lo operativo sigue existiendo, pero ahora con mejor jerarquia visual."
            />
            <button onClick={handleCreateOrder} className="btn btn-primary">
              Nueva orden
            </button>
          </div>

          <div className="rounded-[1.75rem] border border-[#e5ddd2] bg-[#171717] p-6 text-white">
            <p className="eyebrow text-white/55">Panel rapido</p>
            <div className="mt-5 grid grid-cols-2 gap-3">
              <div className="rounded-[1.25rem] bg-white/6 p-4">
                <p className="text-3xl font-semibold">{totalOrders}</p>
                <p className="mt-1 text-xs uppercase tracking-[0.18em] text-white/60">
                  Ordenes
                </p>
              </div>
              <div className="rounded-[1.25rem] bg-white/6 p-4">
                <p className="text-3xl font-semibold">{pagination.totalPages || 1}</p>
                <p className="mt-1 text-xs uppercase tracking-[0.18em] text-white/60">
                  Paginas
                </p>
              </div>
            </div>
            <p className="mt-4 text-sm text-white/68">
              Usa filtros por estado o email y entra a cada pedido para revisar timeline, acciones
              y direccion de envio.
            </p>
          </div>
        </div>
      </section>

      <OrderFilters
        filters={filters}
        statusOptions={orderStatuses as string[]}
        onFiltersChange={handleFiltersChange}
        onClearFilters={resetFilters}
      />

      <section className="space-y-6">
        {isLoading && orders.length === 0 ? (
          <div className="surface flex items-center justify-center py-16">
            <div className="text-center">
              <Spinner size="lg" />
              <p className="mt-4 text-sm text-slate-500">Cargando ordenes privadas...</p>
            </div>
          </div>
        ) : error ? (
          <OrdersErrorState error={error} onRetry={() => void refresh()} />
        ) : !orders || orders.length === 0 ? (
          <OrdersEmptyState onCreate={handleCreateOrder} />
        ) : (
          <>
            <div className="space-y-4">
              {(orders as OrderModel[]).map((order) => (
                <OrderCard
                  key={order.id}
                  order={order}
                  onClick={(selectedOrderId: string) =>
                    navigate(`/commerce/orders/${selectedOrderId}`)
                  }
                />
              ))}
            </div>

            {pagination.totalPages > 1 ? (
              <div className="surface p-4">
                <Pagination
                  currentPage={filters.page}
                  totalPages={pagination.totalPages}
                  onPageChange={updatePage}
                />
              </div>
            ) : null}
          </>
        )}
      </section>
    </div>
  );
};

export default OrdersPage;
