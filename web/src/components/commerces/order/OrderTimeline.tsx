import { formatOrderDateTime } from '../../../shared/utils';
import {
  ORDER_TIMELINE_EVENT_CONFIG,
  ORDER_TIMELINE_FALLBACK,
} from './orderTimeline.config';

type TimelineEvent = {
  eventId: string;
  type: string;
  occurredAt: string;
  data?: Record<string, unknown>;
};

export default function OrderTimeline({ events }: { events: TimelineEvent[] }) {
  if (!events || events.length === 0) {
    return <div className="py-8 text-center text-slate-500">No hay eventos para mostrar</div>;
  }

  return (
    <div className="flow-root">
      <ul className="-mb-8">
        {events.map((event: TimelineEvent, eventIdx: number) => {
          const config = ORDER_TIMELINE_EVENT_CONFIG[event.type] || {
            ...ORDER_TIMELINE_FALLBACK,
            label: event.type,
          };
          const EventIcon = config.Icon;

          return (
            <li key={event.eventId}>
              <div className="relative pb-8">
                {eventIdx !== events.length - 1 ? (
                  <span
                    className="absolute left-4 top-4 -ml-px h-full w-0.5 bg-[#e7ddd0]"
                    aria-hidden="true"
                  />
                ) : null}
                <div className="relative flex space-x-3">
                  <div>
                    <span
                      className={`flex h-8 w-8 items-center justify-center rounded-full ${config.color} ring-8 ring-[#faf6ef]`}
                    >
                      <EventIcon className="h-4 w-4 text-white" />
                    </span>
                  </div>
                  <div className="flex min-w-0 flex-1 justify-between space-x-4 pt-1.5">
                    <div>
                      <p className="text-sm font-medium text-ink">{config.label}</p>
                      {event.data && Object.keys(event.data).length > 0 ? (
                        <div className="mt-1 text-sm text-slate-500">
                          {Object.entries(event.data).map(([key, value]) => (
                            <div key={key}>
                              <span className="font-medium">{key}:</span> {String(value)}
                            </div>
                          ))}
                        </div>
                      ) : null}
                    </div>
                    <div className="whitespace-nowrap text-right text-sm text-slate-500">
                      <time dateTime={event.occurredAt}>{formatOrderDateTime(event.occurredAt)}</time>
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
