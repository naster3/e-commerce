
import { useState, useEffect } from 'react';
import { useNavigate, useParams } from 'react-router-dom';
import { useOrder } from '../app/hooks';
import { OrderStatusPill, OrderTimeline } from '../components/order';
import Spinner from '../components/ui/Spinner';

type OrderItemModel = {
  name: string;
  sku: string;
  qty: number;
  unitPrice: number;
  subtotal: number;
};

export default function OrderDetailPage() {
  const navigate = useNavigate();
  const { orderId = '' } = useParams();
  const [activeTab, setActiveTab] = useState('details');
  const { order, timeline, isLoading, error, loadTimeline, pay, ship, cancel, refresh } = useOrder(orderId);

  useEffect(() => {
    if (activeTab === 'timeline' && !timeline) {
      loadTimeline();
    }
  }, [activeTab, timeline, loadTimeline]);

  const handlePay = async () => {
    try {
      await pay();
      await refresh();
      if (timeline) loadTimeline();
    } catch (err) {
      console.error('Error al pagar:', err);
    }
  };

  const handleShip = async () => {
    try {
      await ship('DHL');
      await refresh();
      if (timeline) loadTimeline();
    } catch (err) {
      console.error('Error al enviar:', err);
    }
  };

  const handleCancel = async () => {
    if (window.confirm('¿Estás seguro de cancelar esta orden?')) {
      try {
        await cancel('Cancelada por el usuario');
        await refresh();
        if (timeline) loadTimeline();
      } catch (err) {
        console.error('Error al cancelar:', err);
      }
    }
  };

  if (isLoading && !order) {
    return (
      <div className="min-h-screen bg-gray-50 flex items-center justify-center">
        <Spinner size="lg" />
      </div>
    );
  }

  if (error || !order) {
    return (
      <div className="min-h-screen bg-gray-50 flex items-center justify-center">
        <div className="text-center">
          <h2 className="text-2xl font-bold text-gray-900">Orden no encontrada</h2>
          <p className="mt-2 text-gray-600">La orden que buscas no existe o fue eliminada</p>
          <button
            onClick={() => navigate('/commerce/orders')}
            className="mt-4 inline-block text-primary-600 hover:text-primary-500"
          >
            Volver a órdenes
          </button>
        </div>
      </div>
    );
  }

  const canPay = order.status === 'PENDING_PAYMENT';
  const canShip = order.status === 'PAID' || order.status === 'FULFILLMENT_IN_PROGRESS';
  const canCancel = !['SHIPPED', 'CANCELLED'].includes(order.status);

  return (
    <div className="min-h-screen bg-gray-50">
      <header className="bg-white shadow">
        <div className="max-w-7xl mx-auto py-6 px-4 sm:px-6 lg:px-8">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-4">
              <button
                onClick={() => navigate('/commerce/orders')}
                className="text-gray-400 hover:text-gray-600"
              >
                <svg className="h-6 w-6" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M15 19l-7-7 7-7" />
                </svg>
              </button>
              <div>
                <h1 className="text-2xl font-bold text-gray-900">{order.id}</h1>
                <div className="mt-1">
                  <OrderStatusPill status={order.status} />
                </div>
              </div>
            </div>
            <div className="text-right">
              <p className="text-2xl font-bold text-gray-900">${order.total.toFixed(2)}</p>
              <p className="text-sm text-gray-500">{order.currency}</p>
            </div>
          </div>
        </div>
      </header>

      <main className="max-w-7xl mx-auto py-6 sm:px-6 lg:px-8">
        <div className="px-4 sm:px-0 mb-6">
          <div className="border-b border-gray-200">
            <nav className="-mb-px flex space-x-8">
              <button
                onClick={() => setActiveTab('details')}
                className={`${activeTab === 'details'
                  ? 'border-primary-500 text-primary-600'
                  : 'border-transparent text-gray-500 hover:text-gray-700 hover:border-gray-300'
                  } whitespace-nowrap py-4 px-1 border-b-2 font-medium text-sm`}
              >
                Detalles
              </button>
              <button
                onClick={() => setActiveTab('timeline')}
                className={`${activeTab === 'timeline'
                  ? 'border-primary-500 text-primary-600'
                  : 'border-transparent text-gray-500 hover:text-gray-700 hover:border-gray-300'
                  } whitespace-nowrap py-4 px-1 border-b-2 font-medium text-sm`}
              >
                Timeline
              </button>
            </nav>
          </div>
        </div>

        <div className="px-4 sm:px-0">
          {activeTab === 'details' ? (
            <div className="space-y-6">
              <div className="bg-white shadow rounded-lg p-6">
                <h3 className="text-lg font-medium text-gray-900 mb-4">Acciones</h3>
                <div className="flex flex-wrap gap-3">
                  {canPay && (
                    <button
                      onClick={handlePay}
                      disabled={isLoading}
                      className="inline-flex items-center px-4 py-2 border border-transparent text-sm font-medium rounded-md shadow-sm text-white bg-green-600 hover:bg-green-700 disabled:opacity-50"
                    >
                      {isLoading ? 'Procesando...' : 'Procesar Pago'}
                    </button>
                  )}
                  {canShip && (
                    <button
                      onClick={handleShip}
                      disabled={isLoading}
                      className="inline-flex items-center px-4 py-2 border border-transparent text-sm font-medium rounded-md shadow-sm text-white bg-blue-600 hover:bg-blue-700 disabled:opacity-50"
                    >
                      {isLoading ? 'Enviando...' : 'Enviar Orden'}
                    </button>
                  )}
                  {canCancel && (
                    <button
                      onClick={handleCancel}
                      disabled={isLoading}
                      className="inline-flex items-center px-4 py-2 border border-transparent text-sm font-medium rounded-md shadow-sm text-white bg-red-600 hover:bg-red-700 disabled:opacity-50"
                    >
                      {isLoading ? 'Cancelando...' : 'Cancelar Orden'}
                    </button>
                  )}
                </div>
              </div>

              <div className="bg-white shadow rounded-lg p-6">
                <h3 className="text-lg font-medium text-gray-900 mb-4">Cliente</h3>
                <dl className="grid grid-cols-1 gap-4 sm:grid-cols-2">
                  <div>
                    <dt className="text-sm font-medium text-gray-500">Nombre</dt>
                    <dd className="mt-1 text-sm text-gray-900">{order.customer.name}</dd>
                  </div>
                  <div>
                    <dt className="text-sm font-medium text-gray-500">Email</dt>
                    <dd className="mt-1 text-sm text-gray-900">{order.customer.email}</dd>
                  </div>
                </dl>
              </div>

              <div className="bg-white shadow rounded-lg p-6">
                <h3 className="text-lg font-medium text-gray-900 mb-4">Items</h3>
                <div className="overflow-x-auto">
                  <table className="min-w-full divide-y divide-gray-200">
                    <thead>
                      <tr>
                        <th className="px-3 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                          Producto
                        </th>
                        <th className="px-3 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                          SKU
                        </th>
                        <th className="px-3 py-3 text-right text-xs font-medium text-gray-500 uppercase tracking-wider">
                          Cantidad
                        </th>
                        <th className="px-3 py-3 text-right text-xs font-medium text-gray-500 uppercase tracking-wider">
                          Precio Unit.
                        </th>
                        <th className="px-3 py-3 text-right text-xs font-medium text-gray-500 uppercase tracking-wider">
                          Subtotal
                        </th>
                      </tr>
                    </thead>
                    <tbody className="bg-white divide-y divide-gray-200">
                      {(order.items as OrderItemModel[]).map((item, idx) => (
                        <tr key={idx}>
                          <td className="px-3 py-4 whitespace-nowrap text-sm font-medium text-gray-900">
                            {item.name}
                          </td>
                          <td className="px-3 py-4 whitespace-nowrap text-sm text-gray-500">
                            {item.sku}
                          </td>
                          <td className="px-3 py-4 whitespace-nowrap text-sm text-gray-500 text-right">
                            {item.qty}
                          </td>
                          <td className="px-3 py-4 whitespace-nowrap text-sm text-gray-500 text-right">
                            ${item.unitPrice.toFixed(2)}
                          </td>
                          <td className="px-3 py-4 whitespace-nowrap text-sm text-gray-900 text-right font-medium">
                            ${item.subtotal.toFixed(2)}
                          </td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              </div>

              <div className="grid grid-cols-1 gap-6 sm:grid-cols-2">
                <div className="bg-white shadow rounded-lg p-6">
                  <h3 className="text-lg font-medium text-gray-900 mb-4">Dirección de Envío</h3>
                  <address className="text-sm text-gray-900 not-italic">
                    {order.shippingAddress.street}<br />
                    {order.shippingAddress.city}, {order.shippingAddress.state} {order.shippingAddress.zipCode}<br />
                    {order.shippingAddress.country}<br />
                    {order.shippingAddress.phone && <span>Tel: {order.shippingAddress.phone}</span>}
                  </address>
                </div>
                <div className="bg-white shadow rounded-lg p-6">
                  <h3 className="text-lg font-medium text-gray-900 mb-4">Dirección de Facturación</h3>
                  <address className="text-sm text-gray-900 not-italic">
                    {order.billingAddress.street}<br />
                    {order.billingAddress.city}, {order.billingAddress.state} {order.billingAddress.zipCode}<br />
                    {order.billingAddress.country}<br />
                    {order.billingAddress.phone && <span>Tel: {order.billingAddress.phone}</span>}
                  </address>
                </div>
              </div>
            </div>
          ) : (
            <div className="bg-white shadow rounded-lg p-6">
              <h3 className="text-lg font-medium text-gray-900 mb-4">Historial de Eventos</h3>
              {timeline ? (
                <OrderTimeline events={timeline.events} />
              ) : (
                <div className="flex justify-center py-8">
                  <Spinner />
                </div>
              )}
            </div>
          )}
        </div>
      </main>
    </div>
  );
}
