
import OrderStatusPill from './OrderStatusPill';

type OrderCardModel = {
  id: string;
  status: string;
  customer: { name: string; email: string };
  createdAt: string;
  total: number;
  currency: string;
  trackingNumber?: string;
};

type OrderCardProps = {
  order: OrderCardModel;
  onClick?: (orderId: string) => void;
};

export default function OrderCard({ order, onClick }: OrderCardProps) {
  const formatDate = (dateString: string) => {
    const date = new Date(dateString);
    return date.toLocaleDateString('es-ES', { 
      day: '2-digit', 
      month: 'short', 
      year: 'numeric' 
    });
  };

  return (
    <div
      onClick={() => onClick && onClick(order.id)}
      className="block hover:bg-gray-50 transition-colors cursor-pointer"
    >
      <div className="px-4 py-4 sm:px-6">
        <div className="flex items-center justify-between">
          <div className="flex-1 min-w-0">
            <div className="flex items-center gap-3">
              <p className="text-sm font-medium text-primary-600 truncate">
                {order.id}
              </p>
              <OrderStatusPill status={order.status} />
            </div>
            
            <div className="mt-2 flex flex-col sm:flex-row sm:gap-4">
              <div className="flex items-center text-sm text-gray-500">
                <svg
                  className="flex-shrink-0 mr-1.5 h-5 w-5 text-gray-400"
                  viewBox="0 0 20 20"
                  fill="currentColor"
                  aria-hidden="true"
                >
                  <path d="M10 8a3 3 0 100-6 3 3 0 000 6zM3.465 14.493a1.23 1.23 0 00.41 1.412A9.957 9.957 0 0010 18c2.31 0 4.438-.784 6.131-2.1.43-.333.604-.903.408-1.41a7.002 7.002 0 00-13.074.003z" />
                </svg>
                {order.customer.name}
              </div>
              
              <div className="flex items-center text-sm text-gray-500">
                <svg
                  className="flex-shrink-0 mr-1.5 h-5 w-5 text-gray-400"
                  viewBox="0 0 20 20"
                  fill="currentColor"
                  aria-hidden="true"
                >
                  <path d="M3 4a2 2 0 00-2 2v1.161l8.441 4.221a1.25 1.25 0 001.118 0L19 7.162V6a2 2 0 00-2-2H3z" />
                  <path d="M19 8.839l-7.77 3.885a2.75 2.75 0 01-2.46 0L1 8.839V14a2 2 0 002 2h14a2 2 0 002-2V8.839z" />
                </svg>
                {order.customer.email}
              </div>
              
              <div className="flex items-center text-sm text-gray-500">
                <svg
                  className="flex-shrink-0 mr-1.5 h-5 w-5 text-gray-400"
                  viewBox="0 0 20 20"
                  fill="currentColor"
                  aria-hidden="true"
                >
                  <path
                    fillRule="evenodd"
                    d="M5.75 2a.75.75 0 01.75.75V4h7V2.75a.75.75 0 011.5 0V4h.25A2.75 2.75 0 0118 6.75v8.5A2.75 2.75 0 0115.25 18H4.75A2.75 2.75 0 012 15.25v-8.5A2.75 2.75 0 014.75 4H5V2.75A.75.75 0 015.75 2zm-1 5.5c-.69 0-1.25.56-1.25 1.25v6.5c0 .69.56 1.25 1.25 1.25h10.5c.69 0 1.25-.56 1.25-1.25v-6.5c0-.69-.56-1.25-1.25-1.25H4.75z"
                    clipRule="evenodd"
                  />
                </svg>
                {formatDate(order.createdAt)}
              </div>
            </div>
          </div>
          
          <div className="ml-5 flex-shrink-0 flex flex-col items-end">
            <p className="text-lg font-semibold text-gray-900">
              ${order.total.toFixed(2)}
            </p>
            <p className="text-xs text-gray-500">{order.currency}</p>
            {order.trackingNumber && (
              <p className="mt-1 text-xs text-gray-500">
                Tracking: {order.trackingNumber}
              </p>
            )}
          </div>
        </div>
      </div>
    </div>
  );
}
