
const EVENT_CONFIG: Record<string, { label: string; icon: string; color: string }> = {
  OrderPlaced: {
    label: 'Orden Creada',
    icon: '📋',
    color: 'bg-blue-500',
  },
  OrderPaid: {
    label: 'Pago Procesado',
    icon: '💳',
    color: 'bg-green-500',
  },
  OrderShipped: {
    label: 'Orden Enviada',
    icon: '📦',
    color: 'bg-purple-500',
  },
  OrderDelivered: {
    label: 'Orden Entregada',
    icon: '✅',
    color: 'bg-green-600',
  },
  OrderCancelled: {
    label: 'Orden Cancelada',
    icon: '❌',
    color: 'bg-red-500',
  },
};

type TimelineEvent = {
  eventId: string;
  type: string;
  occurredAt: string;
  data?: Record<string, unknown>;
};

export default function OrderTimeline({ events }: { events: TimelineEvent[] }) {
  const formatDateTime = (dateString: string) => {
    const date = new Date(dateString);
    return date.toLocaleDateString('es-ES', { 
      day: '2-digit', 
      month: 'short', 
      year: 'numeric',
      hour: '2-digit',
      minute: '2-digit'
    });
  };

  if (!events || events.length === 0) {
    return (
      <div className="text-center py-8 text-gray-500">
        No hay eventos para mostrar
      </div>
    );
  }

  return (
    <div className="flow-root">
      <ul className="-mb-8">
        {events.map((event: TimelineEvent, eventIdx: number) => {
          const config = EVENT_CONFIG[event.type] || {
            label: event.type,
            icon: '•',
            color: 'bg-gray-500',
          };

          return (
            <li key={event.eventId}>
              <div className="relative pb-8">
                {eventIdx !== events.length - 1 && (
                  <span
                    className="absolute top-4 left-4 -ml-px h-full w-0.5 bg-gray-200"
                    aria-hidden="true"
                  />
                )}
                <div className="relative flex space-x-3">
                  <div>
                    <span
                      className={`h-8 w-8 rounded-full ${config.color} flex items-center justify-center ring-8 ring-white`}
                    >
                      <span className="text-white text-sm">{config.icon}</span>
                    </span>
                  </div>
                  <div className="flex min-w-0 flex-1 justify-between space-x-4 pt-1.5">
                    <div>
                      <p className="text-sm font-medium text-gray-900">{config.label}</p>
                      {event.data && Object.keys(event.data).length > 0 && (
                        <div className="mt-1 text-sm text-gray-500">
                          {Object.entries(event.data).map(([key, value]) => (
                            <div key={key}>
                              <span className="font-medium">{key}:</span> {String(value)}
                            </div>
                          ))}
                        </div>
                      )}
                    </div>
                    <div className="whitespace-nowrap text-right text-sm text-gray-500">
                      <time dateTime={event.occurredAt}>
                        {formatDateTime(event.occurredAt)}
                      </time>
                    </div>
                  </div>
                </div>
              </div>
            </li>
          );
        })}
      </ul>
    </div>
  );
}
