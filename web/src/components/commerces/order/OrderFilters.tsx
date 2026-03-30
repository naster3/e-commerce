import type { FormEvent } from 'react';
import { useEffect, useState } from 'react';
import {
  normalizeOrderStatusOptions,
  ORDER_STATUS_LABELS,
  type OrderStatusOption,
} from './orderStatusConfig';

const FALLBACK_STATUS_OPTIONS = [
  { value: '', label: 'Todos los estados' },
  { value: 'CREATED', label: 'Creada' },
  { value: 'PENDING_PAYMENT', label: 'Pendiente de pago' },
  { value: 'PAID', label: 'Pagada' },
  { value: 'FULFILLMENT_IN_PROGRESS', label: 'En preparacion' },
  { value: 'SHIPPED', label: 'Enviada' },
  { value: 'CANCELLED', label: 'Cancelada' },
];

type OrderFiltersState = { status: string; customerEmail: string };

type OrderFiltersProps = {
  filters: OrderFiltersState;
  statusOptions: Array<string | OrderStatusOption>;
  onFiltersChange: (filters: OrderFiltersState) => void;
  onClearFilters: () => void;
};

export default function OrderFilters({
  filters,
  statusOptions,
  onFiltersChange,
  onClearFilters,
}: OrderFiltersProps) {
  const [localFilters, setLocalFilters] = useState(filters);

  useEffect(() => {
    setLocalFilters(filters);
  }, [filters]);

  const selectOptions = [
    { value: '', label: 'Todos los estados' },
    ...((statusOptions || []).length > 0
      ? normalizeOrderStatusOptions(statusOptions).map((status) => ({
          value: status.value,
          label: status.label || ORDER_STATUS_LABELS[status.value] || status.value,
        }))
      : FALLBACK_STATUS_OPTIONS.slice(1)),
  ];

  const handleChange = (field: keyof OrderFiltersState, value: string) => {
    setLocalFilters((prev) => ({ ...prev, [field]: value }));
  };

  const handleSubmit = (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault();
    onFiltersChange(localFilters);
  };

  const handleClear = () => {
    setLocalFilters({ status: '', customerEmail: '' });
    onClearFilters();
  };

  return (
    <form onSubmit={handleSubmit} className="surface space-y-5 p-5 md:p-6">
      <div className="space-y-1">
        <p className="eyebrow">Filtrar ordenes</p>
        <h2 className="text-2xl font-semibold text-ink">Ajusta el listado sin perder contexto.</h2>
        <p className="max-w-2xl text-sm text-slate-600">
          Filtra por estado o email cuando necesites encontrar una orden puntual dentro del flujo
          privado.
        </p>
      </div>

      <div className="grid grid-cols-1 gap-4 lg:grid-cols-[1fr_1.2fr_auto]">
        <div>
          <label htmlFor="status" className="block text-sm font-medium text-ink">
            Estado
          </label>
          <select
            id="status"
            name="status"
            value={localFilters.status}
            onChange={(event) => handleChange('status', event.target.value)}
            className="input mt-2"
          >
            {selectOptions.map((option) => (
              <option key={option.value} value={option.value}>
                {option.label}
              </option>
            ))}
          </select>
        </div>

        <div>
          <label htmlFor="customerEmail" className="block text-sm font-medium text-ink">
            Email del cliente
          </label>
          <input
            type="text"
            id="customerEmail"
            name="customerEmail"
            value={localFilters.customerEmail}
            onChange={(event) => handleChange('customerEmail', event.target.value)}
            autoComplete="email"
            placeholder="Buscar por email"
            className="input mt-2"
          />
        </div>

        <div className="flex flex-wrap items-end gap-2">
          <button type="submit" className="btn btn-primary">
            Filtrar
          </button>
          <button type="button" onClick={handleClear} className="btn btn-secondary">
            Limpiar
          </button>
        </div>
      </div>
    </form>
  );
}
