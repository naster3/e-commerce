
import type { FormEvent } from 'react';
import { useState } from 'react';

const FALLBACK_STATUS_OPTIONS = [
  { value: '', label: 'Todos los estados' },
  { value: 'CREATED', label: 'Creada' },
  { value: 'PENDING_PAYMENT', label: 'Pendiente de Pago' },
  { value: 'PAID', label: 'Pagada' },
  { value: 'FULFILLMENT_IN_PROGRESS', label: 'En Preparación' },
  { value: 'SHIPPED', label: 'Enviada' },
  { value: 'CANCELLED', label: 'Cancelada' },
];

type OrderStatusOption = { value: string; label?: string };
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
  const selectOptions = [
    { value: '', label: 'Todos los estados' },
    ...((statusOptions || []).length > 0
      ? statusOptions.map((status) =>
        typeof status === 'string'
          ? { value: status, label: status }
          : {
            value: status.value,
            label: status.label || status.value,
          }
      )
      : FALLBACK_STATUS_OPTIONS.slice(1)),
  ];

  const handleChange = (field: keyof OrderFiltersState, value: string) => {
    setLocalFilters((prev) => ({ ...prev, [field]: value }));
  };

  const handleSubmit = (e: FormEvent<HTMLFormElement>) => {
    e.preventDefault();
    onFiltersChange(localFilters);
  };

  const handleClear = () => {
    setLocalFilters({ status: '', customerEmail: '' });
    onClearFilters();
  };

  return (
    <form onSubmit={handleSubmit} className="bg-white p-4 rounded-lg shadow space-y-4">
      <div className="grid grid-cols-1 gap-4 sm:grid-cols-3">
        <div>
          <label htmlFor="status" className="block text-sm font-medium text-gray-700">
            Estado
          </label>
          <select
            id="status"
            value={localFilters.status}
            onChange={(e) => handleChange('status', e.target.value)}
            className="mt-1 block w-full rounded-md border-gray-300 shadow-sm focus:border-primary-500 focus:ring-primary-500 sm:text-sm"
          >
            {selectOptions.map((option) => (
              <option key={option.value} value={option.value}>
                {option.label}
              </option>
            ))}
          </select>
        </div>

        <div>
          <label htmlFor="customerEmail" className="block text-sm font-medium text-gray-700">
            Email del cliente
          </label>
          <input
            type="text"
            id="customerEmail"
            value={localFilters.customerEmail}
            onChange={(e) => handleChange('customerEmail', e.target.value)}
            placeholder="Buscar por email..."
            className="mt-1 block w-full rounded-md border-gray-300 shadow-sm focus:border-primary-500 focus:ring-primary-500 sm:text-sm"
          />
        </div>

        <div className="flex items-end gap-2">
          <button
            type="submit"
            className="flex-1 inline-flex justify-center items-center px-4 py-2 border border-transparent text-sm font-medium rounded-md shadow-sm text-white bg-primary-600 hover:bg-primary-700 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-primary-500"
          >
            Filtrar
          </button>
          <button
            type="button"
            onClick={handleClear}
            className="inline-flex justify-center items-center px-4 py-2 border border-gray-300 text-sm font-medium rounded-md text-gray-700 bg-white hover:bg-gray-50 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-primary-500"
          >
            Limpiar
          </button>
        </div>
      </div>
    </form>
  );
}
