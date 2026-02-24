
import { useEffect } from 'react';
import type { ComponentProps } from 'react';
import { useNavigate } from 'react-router-dom';
import { useOrders } from '../app/hooks';
import { OrderCard, OrderFilters } from '../components/order';
import Spinner from '../components/ui/Spinner';
import EmptyState from '../components/ui/EmptyState';
import Pagination from '../components/ui/Pagination';

type OrderModel = ComponentProps<typeof OrderCard>['order'];

export default function OrdersPage() {
  const navigate = useNavigate();
  const {
    orders,
    filters,
    pagination,
    isLoading,
    error,
    orderStatuses,
    updateFilters,
    updatePage,
    resetFilters,
    refresh
  } = useOrders();

  useEffect(() => {
    refresh();
  }, [filters, refresh]);

  const handleFiltersChange = (newFilters: Record<string, unknown>) => {
    updateFilters(newFilters);
  };

  const handlePageChange = (page: number) => {
    updatePage(page);
  };

  const handleClearFilters = () => {
    resetFilters();
  };

  return (
    <div className="min-h-screen bg-gray-50">
      <header className="bg-white shadow">
        <div className="max-w-7xl mx-auto py-6 px-4 sm:px-6 lg:px-8">
          <div className="flex justify-between items-center">
            <h1 className="text-3xl font-bold text-gray-900">Órdenes</h1>
            <button
              onClick={() => navigate('/commerce/checkout')}
              className="inline-flex items-center px-4 py-2 border border-transparent text-sm font-medium rounded-md shadow-sm text-white bg-primary-600 hover:bg-primary-700 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-primary-500"
            >
              <svg
                className="-ml-1 mr-2 h-5 w-5"
                xmlns="http://www.w3.org/2000/svg"
                viewBox="0 0 20 20"
                fill="currentColor"
              >
                <path
                  fillRule="evenodd"
                  d="M10 3a1 1 0 011 1v5h5a1 1 0 110 2h-5v5a1 1 0 11-2 0v-5H4a1 1 0 110-2h5V4a1 1 0 011-1z"
                  clipRule="evenodd"
                />
              </svg>
              Nueva Orden
            </button>
          </div>
        </div>
      </header>

      <main className="max-w-7xl mx-auto py-6 sm:px-6 lg:px-8">
        <div className="px-4 sm:px-0 mb-6">
          <OrderFilters
            filters={filters}
            statusOptions={orderStatuses as string[]}
            onFiltersChange={handleFiltersChange}
            onClearFilters={handleClearFilters}
          />
        </div>

        <div className="px-4 sm:px-0">
          {isLoading && orders.length === 0 ? (
            <div className="flex justify-center items-center py-12">
              <Spinner size="lg" />
            </div>
          ) : error ? (
            <div className="bg-red-50 border border-red-200 rounded-lg p-4">
              <div className="flex">
                <div className="flex-shrink-0">
                  <svg
                    className="h-5 w-5 text-red-400"
                    viewBox="0 0 20 20"
                    fill="currentColor"
                  >
                    <path
                      fillRule="evenodd"
                      d="M10 18a8 8 0 100-16 8 8 0 000 16zM8.28 7.22a.75.75 0 00-1.06 1.06L8.94 10l-1.72 1.72a.75.75 0 101.06 1.06L10 11.06l1.72 1.72a.75.75 0 101.06-1.06L11.06 10l1.72-1.72a.75.75 0 00-1.06-1.06L10 8.94 8.28 7.22z"
                      clipRule="evenodd"
                    />
                  </svg>
                </div>
                <div className="ml-3">
                  <h3 className="text-sm font-medium text-red-800">Error al cargar órdenes</h3>
                  <p className="mt-1 text-sm text-red-700">{String(error)}</p>
                  <button
                    onClick={() => void refresh()}
                    className="mt-2 text-sm font-medium text-red-600 hover:text-red-500"
                  >
                    Reintentar
                  </button>
                </div>
              </div>
            </div>
          ) : !orders || orders.length === 0 ? (
            <EmptyState
              title="No hay órdenes"
              description="Comienza creando tu primera orden"
              action={
                <button
                  onClick={() => navigate('/commerce/checkout')}
                  className="inline-flex items-center px-4 py-2 border border-transparent text-sm font-medium rounded-md shadow-sm text-white bg-primary-600 hover:bg-primary-700"
                >
                  Nueva Orden
                </button>
              }
            />
          ) : (
            <>
              <div className="bg-white shadow overflow-hidden sm:rounded-md">
                <ul className="divide-y divide-gray-200">
                  {(orders as OrderModel[]).map((order) => (
                    <li key={order.id}>
                      <OrderCard
                        order={order}
                        onClick={(orderId: string) => navigate(`/commerce/orders/${orderId}`)}
                      />
                    </li>
                  ))}
                </ul>
              </div>

              {pagination.totalPages > 1 && (
                <div className="mt-6">
                  <Pagination
                    currentPage={filters.page}
                    totalPages={pagination.totalPages}
                    onPageChange={handlePageChange}
                  />
                </div>
              )}
            </>
          )}
        </div>
      </main>
    </div>
  );
}
